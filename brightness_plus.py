#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Яркость+ — лёгкая утилита яркости для KDE Plasma 6 и GNOME Wayland.

  * яркость монитора напрямую через DDC/CI (ddcutil), с запасным
    вариантом через KWin (kscreen-doctor / kscreenctl), GNOME
    (org.gnome.SettingsDaemon.Power) или подсветку
    (/sys/class/backlight, brightnessctl);
  * дополнительное программное затемнение через wayland-слой
    (zwlr_layer_shell) в KDE или полноэкранное click-through-окно
    в GNOME — можно уйти ниже минимальной яркости монитора;
  * контраст: DDC/CI (VCP 12) для внешних мониторов и программная
    ICC-кривая для ноутбуков и экранов без DDC/CI (KWin или colord).

CLI (для глобальных сочетаний клавиш):
    brightness-plus show
    brightness-plus set 40        # яркость монитора, 0..100
    brightness-plus contrast 70   # контрастность, 0..100
    brightness-plus dim 60        # доп. затемнение, 0..90
    brightness-plus up [N] / down [N]
    brightness-plus reset
    brightness-plus monitor 2     # выбрать монитор (1..N)
    brightness-plus refresh       # перечитать список мониторов
    brightness-plus lang de       # язык интерфейса
    brightness-plus desktop gnome # режим рабочего стола: auto|kde|gnome
    brightness-plus powerdevil    # перезапустить plasma-powerdevil (KDE)
    brightness-plus quit
"""

import ctypes
import ctypes.util
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time

from PySide6.QtCore import Property, QObject, QTimer, Signal, Slot
from PySide6.QtGui import QGuiApplication, QIcon
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtQml import QQmlApplicationEngine, QQmlComponent
from PySide6.QtQuick import QQuickWindow

import i18n

APP_ID = "brightness-plus"
__version__ = "1.2.3"
HERE = os.path.dirname(os.path.abspath(__file__))
QML_DIR = "/usr/lib/qt6/qml"  # системные QML-модули (Kirigami, layer-shell)

MAX_DIM = 90  # % черного в программном затемнении
DEBOUNCE = 0.18  # секунд: пауза перед записью в DDC/CI
DDC_RETRIES = 3

GNOME_POWER_DEST = "org.gnome.SettingsDaemon.Power"
GNOME_POWER_PATH = "/org/gnome/SettingsDaemon/Power"
GNOME_SCREEN_IFACE = "org.gnome.SettingsDaemon.Power.Screen"

_DEBUG = bool(os.environ.get("BRIGHTNESS_PLUS_DEBUG"))


def _log(*args) -> None:
    if _DEBUG:
        print("[brightness+]", *args, flush=True)


def _config_path() -> str:
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return os.path.join(base, APP_ID, "config.json")


def _load_config() -> dict:
    try:
        with open(_config_path(), "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _save_config(config: dict) -> None:
    path = _config_path()
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(config, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        os.replace(tmp, path)
    except OSError as exc:
        _log("config save failed:", exc)


class _CIExyY(ctypes.Structure):
    _fields_ = [("x", ctypes.c_double), ("y", ctypes.c_double), ("Y", ctypes.c_double)]


class _CIExyYTRIPLE(ctypes.Structure):
    _fields_ = [("Red", _CIExyY), ("Green", _CIExyY), ("Blue", _CIExyY)]


class IccCurve:
    """Временный ICC-профиль с кривой контраста (через liblcms2)."""

    def __init__(self) -> None:
        self._lib = None
        self._dir = None
        try:
            name = ctypes.util.find_library("lcms2")
            if not name:
                return
            lib = ctypes.CDLL(name)
            lib.cmsCreateRGBProfileTHR.restype = ctypes.c_void_p
            lib.cmsCreateRGBProfileTHR.argtypes = [
                ctypes.c_void_p, ctypes.POINTER(_CIExyY),
                ctypes.POINTER(_CIExyYTRIPLE), ctypes.POINTER(ctypes.c_void_p),
            ]
            lib.cmsBuildTabulatedToneCurve16.restype = ctypes.c_void_p
            lib.cmsBuildTabulatedToneCurve16.argtypes = [
                ctypes.c_void_p, ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint16),
            ]
            lib.cmsWriteRawTag.restype = ctypes.c_int
            lib.cmsWriteRawTag.argtypes = [
                ctypes.c_void_p, ctypes.c_uint32, ctypes.c_void_p, ctypes.c_uint32,
            ]
            lib.cmsSaveProfileToFile.restype = ctypes.c_int
            lib.cmsSaveProfileToFile.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
            lib.cmsCloseProfile.argtypes = [ctypes.c_void_p]
            lib.cmsFreeToneCurve.argtypes = [ctypes.c_void_p]
            self._lib = lib
        except Exception as exc:  # noqa: BLE001
            _log("lcms2 недоступен:", exc)

    @property
    def available(self) -> bool:
        return self._lib is not None

    def _workdir(self) -> str:
        if self._dir is None:
            base = os.environ.get("XDG_RUNTIME_DIR") or tempfile.gettempdir()
            path = os.path.join(base, f"brightness-plus-{os.getuid()}")
            os.makedirs(path, mode=0o700, exist_ok=True)
            self._dir = path
        return self._dir

    def build(self, output: str, contrast: int, dim: int = 0,
              gnome: bool = False) -> str:
        """Создаёт ICC-профиль и возвращает путь.

        gnome=True: контраст и затемнение кладутся в VCGT — Mutter применяет
        только его, а TRC оставляем нейтральным.
        gnome=False: контраст кладётся в TRC для KWin, VCGT нейтральный.
        """
        if self._lib is None:
            return ""
        contrast = max(0, min(100, int(contrast)))
        dim = max(0, min(MAX_DIM, int(dim)))
        safe = re.sub(r"[^A-Za-z0-9_.-]+", "_", output) or "display"
        mode = "g" if gnome else "k"
        path = os.path.join(
            self._workdir(), f"{safe}-{contrast}-{dim}-{mode}.icc"
        )
        if os.path.exists(path):
            return path

        n = 1024
        c = contrast / 100.0
        # 100 % — нейтральная кривая, меньше — сжатие диапазона.
        slope = max(0.02, c)
        offset = (1.0 - slope) / 2.0
        dim_scale = 1.0 - dim / 100.0
        trc = []
        vcgt = []
        for i in range(n):
            x = i / (n - 1)
            if gnome:
                # Mutter берёт из профиля только VCGT: контраст + затемнение.
                trc.append(max(0, min(65535, int(round((x ** 2.2) * 65535)))))
                y = (offset + slope * x) * dim_scale
            else:
                # Профиль описывает более контрастный дисплей, поэтому KWin
                # выдаёт сжатые коды — визуальный контраст падает.
                y = ((x ** 2.2) - offset) / slope
                trc.append(max(0, min(65535, int(round(y * 65535)))))
                y = x  # нейтральный VCGT: затемнение в KDE делает оверлей
            vcgt.append(max(0, min(65535, int(round(y * 65535)))))

        lib = self._lib
        arr = (ctypes.c_uint16 * n)(*trc)
        curves = (ctypes.c_void_p * 3)()
        profile = None
        try:
            for i in range(3):
                curves[i] = lib.cmsBuildTabulatedToneCurve16(None, n, arr)
            white = _CIExyY(0.3127, 0.3290, 1.0)
            prim = _CIExyYTRIPLE(
                _CIExyY(0.64, 0.33, 1.0),
                _CIExyY(0.30, 0.60, 1.0),
                _CIExyY(0.15, 0.06, 1.0),
            )
            profile = lib.cmsCreateRGBProfileTHR(
                None, ctypes.byref(white), ctypes.byref(prim), curves,
            )
            if not profile:
                return ""

            # Apple VCGT: тип(4), каналы(2), элементов(2), байт(2), таблица.
            data = bytearray(b"vcgt" + b"\x00" * 4)
            data += struct.pack(">IHHH", 0, 3, n, 2)
            for _ in range(3):
                data += struct.pack(">" + "H" * n, *vcgt)
            buf = ctypes.create_string_buffer(bytes(data))
            lib.cmsWriteRawTag(profile, 0x76636774, buf, len(data))

            if not lib.cmsSaveProfileToFile(profile, path.encode("utf-8")):
                return ""
            return path
        except Exception as exc:  # noqa: BLE001
            _log("ICC build failed:", exc)
            return ""
        finally:
            for i in range(3):
                if curves[i]:
                    lib.cmsFreeToneCurve(curves[i])
            if profile:
                lib.cmsCloseProfile(profile)

    def remove(self, path: str) -> None:
        if not path:
            return
        try:
            if os.path.exists(path):
                os.remove(path)
        except OSError:
            pass

    def cleanup(self) -> None:
        if self._dir:
            shutil.rmtree(self._dir, ignore_errors=True)
            self._dir = None


class MonitorState:
    """Состояние одного монитора."""

    def __init__(self, key: str, title: str, mode, display: int = 0,
                 output: str = "", hw: int = 100, backend: str = "",
                 hw_max: int = 100, contrast: int = 100,
                 contrast_default: int = 100, contrast_max: int = 100,
                 contrast_mode: str = "icc", color_source: str = "sRGB",
                 color_icc: str = "", backlight_device: str = "",
                 builtin: bool = False) -> None:
        self.key = key
        self.title = title
        self.mode = mode          # "ddc" | "kscreen" | "gnome" | "backlight" | None
        self.display = display    # номер дисплея ddcutil
        self.output = output      # имя выхода KWin / QScreen
        self.hw = hw
        self.hw_max = max(1, hw_max or 100)
        self.dim = 0
        self.contrast = contrast
        self.contrast_default = contrast_default
        self.contrast_max = max(1, contrast_max or 100)
        self.contrast_mode = contrast_mode  # "ddc" | "icc" | None
        self.backend = backend or "KWin"
        self.color_source = color_source or "sRGB"
        self.color_icc = color_icc or ""
        self.backlight_device = backlight_device or ""
        self.builtin = bool(builtin)
        self.icc_path = ""
        self.icc_file = ""
        self.colord_device = ""
        self.original_profile_id = ""
        self.icc_profile_id = ""
        self.ddc_failures = 0
        self.ddc_broken = False


class Brightness(QObject):
    """Управление яркостью. Тяжёлые вызовы ddcutil — в отдельном потоке."""

    hwChanged = Signal()
    dimChanged = Signal()
    contrastChanged = Signal()
    statusChanged = Signal()
    monitorChanged = Signal()
    monitorsChanged = Signal()
    monitorIndexChanged = Signal()
    autostartChanged = Signal()
    trayAvailableChanged = Signal()
    allowCloseChanged = Signal()
    languageChanged = Signal()
    uiChanged = Signal()
    desktopModeChanged = Signal()
    restartRequested = Signal()

    _detected = Signal(object)
    _statusSet = Signal(str)
    _applyFailed = Signal(str)

    def __init__(self, screens=None, desktop_mode: str = "auto",
                 language: str = "") -> None:
        super().__init__()
        self._desktop_mode = (
            desktop_mode if desktop_mode in ("auto", "kde", "gnome") else "auto"
        )
        desktop = (os.environ.get("XDG_CURRENT_DESKTOP") or "").lower()
        detected_gnome = "gnome" in desktop or "unity" in desktop
        detected_kde = "kde" in desktop or "plasma" in desktop
        if self._desktop_mode == "kde":
            self._is_kde, self._is_gnome = True, False
        elif self._desktop_mode == "gnome":
            self._is_kde, self._is_gnome = False, True
        else:
            self._is_kde, self._is_gnome = detected_kde, detected_gnome
        self._language = (
            language if language in i18n.LANGUAGE_CODES
            else i18n.detect_language()
        )
        self._screens = list(screens or [])
        self._monitors: list[MonitorState] = [
            MonitorState("", self._t("st_searching"), None)
        ]
        self._index = 0
        self._status = self._t("st_searching")
        self._ddc = shutil.which("ddcutil")
        self._kscreen = shutil.which("kscreen-doctor")
        self._kscreenctl = shutil.which("kscreenctl")
        self._brightnessctl = shutil.which("brightnessctl")
        self._colormgr = shutil.which("colormgr")
        self._gdbus_bin = shutil.which("gdbus")
        self._tray = False
        self._allow_close = False
        self._window = None
        self._autostart = os.path.exists(self._autostart_path())
        self._icc = IccCurve()
        self._quitting = False
        self._colord_repaired = False

        # очередь «последнее значение побеждает»: (монитор, вид) -> значение
        self._pending: dict[tuple[str, str], int] = {}
        self._pre: dict[str, int] = {}
        self._lock = threading.Lock()
        self._ddc_lock = threading.Lock()
        self._wake = threading.Event()
        self._touched = False

        self._detected.connect(self._on_detected)
        self._statusSet.connect(self._on_status)
        self._applyFailed.connect(self._on_apply_failed)

        threading.Thread(target=self._worker, daemon=True).start()

    # ---------- вспомогательное ----------

    def _t(self, key: str, **kwargs) -> str:
        return i18n.translate(self._language, key, **kwargs)

    def _set_status(self, key: str, **kwargs) -> None:
        self._statusSet.emit(self._t(key, **kwargs))

    def _fail(self, key: str, **kwargs) -> None:
        self._applyFailed.emit(self._t(key, **kwargs))

    def _current(self):
        if 0 <= self._index < len(self._monitors):
            return self._monitors[self._index]
        return None

    def _find(self, key: str):
        for monitor in self._monitors:
            if monitor.key == key:
                return monitor
        return None

    def _queue(self, key: str, kind: str, value: int) -> None:
        if not key:
            # монитор ещё не найден — запомним команду до детекта
            self._pre[kind] = value
            return
        with self._lock:
            self._pending[(key, kind)] = value
        self._wake.set()

    def _autostart_path(self) -> str:
        base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
        return os.path.join(base, "autostart", f"{APP_ID}.desktop")

    def _self_command(self) -> str:
        wrapper = os.path.expanduser("~/.local/bin/brightness-plus")
        if os.path.exists(wrapper):
            return wrapper
        found = shutil.which("brightness-plus")
        if found:
            return found
        return os.path.abspath(sys.argv[0])

    def _autostart_text(self) -> str:
        command = self._self_command().replace('"', '\\"')
        title = self._t("app_title")
        return (
            "[Desktop Entry]\n"
            "Type=Application\n"
            f"Name={title}\n"
            f"Comment={title} — autostart\n"
            f'Exec="{command}" autostart\n'
            "Icon=brightness-plus\n"
            "Terminal=false\n"
            "Categories=System;\n"
            "X-GNOME-Autostart-enabled=true\n"
        )

    # ---------- свойства для QML ----------

    def _get_hw(self) -> int:
        monitor = self._current()
        return monitor.hw if monitor else 100

    def _get_dim(self) -> int:
        monitor = self._current()
        return monitor.dim if monitor else 0

    def _get_contrast(self) -> int:
        monitor = self._current()
        return monitor.contrast if monitor else 100

    def _get_status(self) -> str:
        return self._status

    def _get_monitor(self) -> str:
        monitor = self._current()
        return monitor.title if monitor else ""

    def _get_monitors(self) -> list:
        return [monitor.title for monitor in self._monitors]

    def _get_index(self) -> int:
        return self._index

    def _get_autostart(self) -> bool:
        return self._autostart

    def _get_tray(self) -> bool:
        return self._tray

    def _get_allow_close(self) -> bool:
        return self._allow_close

    def _get_is_kde(self) -> bool:
        return self._is_kde

    def _get_is_gnome(self) -> bool:
        return self._is_gnome

    def ui_file(self) -> str:
        """QML-файл интерфейса: отдельный Adwaita-вид для GNOME."""
        return "MainGnome.qml" if self._is_gnome else "Main.qml"

    def _get_ddc_available(self) -> bool:
        return bool(self._ddc)

    def _get_ui(self) -> dict:
        return i18n.get_ui(self._language)

    def _get_language(self) -> str:
        return self._language

    def _get_language_index(self) -> int:
        return i18n.LANGUAGE_CODES.index(self._language)

    def _get_language_names(self) -> list:
        return [name for _, name in i18n.LANGUAGES]

    def _get_language_codes(self) -> list:
        return list(i18n.LANGUAGE_CODES)

    def _get_desktop_mode(self) -> str:
        return self._desktop_mode

    def _get_desktop_mode_index(self) -> int:
        return ("auto", "kde", "gnome").index(self._desktop_mode)

    def _get_version(self) -> str:
        return __version__

    hw = Property(int, _get_hw, notify=hwChanged)
    dim = Property(int, _get_dim, notify=dimChanged)
    contrast = Property(int, _get_contrast, notify=contrastChanged)
    status = Property(str, _get_status, notify=statusChanged)
    monitor = Property(str, _get_monitor, notify=monitorChanged)
    monitors = Property(list, _get_monitors, notify=monitorsChanged)
    monitorIndex = Property(int, _get_index, notify=monitorIndexChanged)
    autostart = Property(bool, _get_autostart, notify=autostartChanged)
    trayAvailable = Property(bool, _get_tray, notify=trayAvailableChanged)
    allowClose = Property(bool, _get_allow_close, notify=allowCloseChanged)
    isKde = Property(bool, _get_is_kde, constant=True)
    isGnome = Property(bool, _get_is_gnome, constant=True)
    ddcAvailable = Property(bool, _get_ddc_available, constant=True)
    ui = Property(dict, _get_ui, notify=uiChanged)
    language = Property(str, _get_language, notify=languageChanged)
    languageIndex = Property(int, _get_language_index, notify=languageChanged)
    languageNames = Property(list, _get_language_names, constant=True)
    languageCodes = Property(list, _get_language_codes, constant=True)
    desktopMode = Property(str, _get_desktop_mode, notify=desktopModeChanged)
    desktopModeIndex = Property(
        int, _get_desktop_mode_index, notify=desktopModeChanged
    )
    version = Property(str, _get_version, constant=True)

    @Slot(str)
    def setLanguage(self, code: str) -> None:
        if code not in i18n.LANGUAGE_CODES or code == self._language:
            return
        _log("setLanguage", code)
        self._language = code
        config = _load_config()
        config["language"] = code
        _save_config(config)
        self.languageChanged.emit()
        self.uiChanged.emit()
        self._statusSet.emit(self._backend_text())

    @Slot(str)
    def setDesktopMode(self, mode: str) -> None:
        if mode not in ("auto", "kde", "gnome") or mode == self._desktop_mode:
            return
        _log("setDesktopMode", mode)
        self._desktop_mode = mode
        config = _load_config()
        config["desktop"] = mode
        _save_config(config)
        self.desktopModeChanged.emit()
        self._set_status("st_restarting")
        QTimer.singleShot(200, self.restartRequested.emit)

    @Slot()
    def restartApp(self) -> None:
        self.restartRequested.emit()


    @Slot(bool)
    def setTrayAvailable(self, value: bool) -> None:
        if self._tray != value:
            self._tray = value
            self.trayAvailableChanged.emit()

    @Slot(bool)
    def setAllowClose(self, value: bool) -> None:
        if self._allow_close != value:
            self._allow_close = value
            self.allowCloseChanged.emit()

    @Slot(bool)
    def setAutostart(self, enabled: bool) -> None:
        """Создаёт или удаляет .desktop-файл автозапуска."""
        path = self._autostart_path()
        try:
            if enabled:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(self._autostart_text())
            elif os.path.exists(path):
                os.remove(path)
        except OSError as exc:
            self._set_status("st_autostart_error", err=exc)
        state = os.path.exists(path)
        if state != self._autostart:
            self._autostart = state
            self.autostartChanged.emit()

    def attachWindow(self, window) -> None:
        self._window = window

    @Slot()
    def hideWindow(self) -> None:
        if self._window is not None:
            self._window.hide()

    # ---------- публичные слоты ----------

    @Slot(int)
    def setHw(self, value: int) -> None:
        value = max(0, min(100, int(value)))
        monitor = self._current()
        if monitor is None:
            return
        if monitor.key and value == monitor.hw:
            return
        _log("setHw", value)
        self._touched = True
        monitor.hw = value
        self.hwChanged.emit()
        self._queue(monitor.key, "hw", value)

    @Slot(int)
    def setContrast(self, value: int) -> None:
        value = max(0, min(100, int(value)))
        monitor = self._current()
        if monitor is None:
            return
        if monitor.key and value == monitor.contrast:
            return
        self._touched = True
        _log("setContrast", value)
        monitor.contrast = value
        self.contrastChanged.emit()
        self._queue(monitor.key, "contrast", value)

    @Slot(int)
    def setDim(self, value: int) -> None:
        value = max(0, min(MAX_DIM, int(value)))
        monitor = self._current()
        if monitor is None:
            return
        if value == monitor.dim:
            return
        self._touched = True
        _log("setDim", value)
        monitor.dim = value
        self.dimChanged.emit()
        if self._is_gnome:
            # В GNOME затемнение — гамма-LUT через colord, а не оверлей.
            self._queue(monitor.key, "dim", value)

    @Slot(int)
    def selectMonitor(self, index: int) -> None:
        if 0 <= index < len(self._monitors) and index != self._index:
            self._index = index
            _log("selectMonitor", index, self._monitors[index].title)
            self.monitorIndexChanged.emit()
            self.monitorChanged.emit()
            self.hwChanged.emit()
            self.dimChanged.emit()
            self.contrastChanged.emit()
            self._statusSet.emit(self._backend_text())

    @Slot()
    def reset(self) -> None:
        # сбрасываем все мониторы, а не только выбранный
        self._touched = True
        for monitor in self._monitors:
            monitor.dim = 0
            monitor.hw = 100
            monitor.contrast = monitor.contrast_default
            self._queue(monitor.key, "hw", 100)
            self._queue(monitor.key, "contrast", monitor.contrast_default)
            if self._is_gnome:
                self._queue(monitor.key, "dim", 0)
        self.hwChanged.emit()
        self.dimChanged.emit()
        self.contrastChanged.emit()

    @Slot()
    def cleanup(self) -> None:
        """Возвращает цветовые профили и убирает временные ICC-файлы."""
        if self._quitting:
            return
        self._quitting = True
        self._wake.set()
        for monitor in self._monitors:
            if monitor.icc_path or monitor.contrast_mode == "icc":
                self._restore_icc(monitor)
        self._icc.cleanup()

    @Slot()
    def refresh(self) -> None:
        """Повторно ищет мониторы (полезно после подключения кабеля)."""
        self._screens = self._collect_screens()
        self._set_status("st_searching")

        def run() -> None:
            try:
                items = self._probe()
                self._detected.emit(items)
            except Exception as exc:  # noqa: BLE001
                _log("probe failed", exc)
                self._set_status("st_no_access")

        threading.Thread(target=run, daemon=True).start()

    @Slot()
    def restartPowerDevil(self) -> None:
        """Перезапускает plasma-powerdevil, если яркость залипла."""
        previous = self._status
        powerdevil_busy = True
        self._set_status("st_powerdevil_restarting")

        def restore() -> None:
            nonlocal powerdevil_busy
            if powerdevil_busy:
                powerdevil_busy = False
                self._statusSet.emit(previous)

        def run() -> None:
            try:
                res = subprocess.run(
                    ["systemctl", "--user", "restart", "plasma-powerdevil.service"],
                    capture_output=True,
                    text=True,
                    timeout=20,
                )
            except Exception as exc:  # noqa: BLE001 — показываем причину пользователю
                self._set_status("st_powerdevil", reason=exc)
                return
            if res.returncode == 0:
                self._set_status("st_powerdevil_restarted")
            else:
                lines = (res.stderr or res.stdout or "").strip().splitlines()
                reason = lines[-1] if lines else f"код {res.returncode}"
                self._set_status("st_powerdevil", reason=reason)

        threading.Thread(target=run, daemon=True).start()
        QTimer.singleShot(22000, restore)

    # ---------- фоновая часть ----------

    def _worker(self) -> None:
        _log("worker start")
        try:
            items = self._probe()
            self._detected.emit(items)
        except Exception as exc:  # noqa: BLE001
            _log("probe failed", exc)
            self._set_status("st_no_access")

        while not self._quitting:
            self._wake.wait()
            self._wake.clear()
            if self._quitting:
                break
            # debounce: ползунок успевает доехать, а DDC/CI не дёргается зря
            time.sleep(DEBOUNCE)
            if self._quitting:
                break
            with self._lock:
                pending = self._pending
                self._pending = {}
            for (key, kind), value in pending.items():
                monitor = self._find(key)
                if monitor is None:
                    continue
                _log("apply", key, kind, value)
                if kind == "hw":
                    self._apply_hw(monitor, value)
                elif kind == "contrast":
                    self._apply_contrast(monitor, value)
                elif kind == "dim":
                    self._apply_dim(monitor, value)

    # ---------- поиск мониторов и бэкендов ----------

    @staticmethod
    def _percent(value: int, maximum: int) -> int:
        maximum = max(1, int(maximum or 100))
        return max(0, min(100, int(round(int(value) * 100 / maximum))))

    @staticmethod
    def _connector_key(name: str) -> str:
        """Приводит имена выходов ddcutil/KWin/QScreen к общему виду."""
        name = re.sub(r"^card\d+-", "", name or "")
        name = re.sub(r"^(HDMI|DP|DVI|VGA)-A-(\d+)$", r"\1-\2", name)
        return name.lower()

    @staticmethod
    def _collect_screens() -> list:
        """Снимок QScreen: имя, человекочитаемое название, встроенность."""
        result = []
        for screen in QGuiApplication.screens():
            title = " ".join(
                part for part in (screen.manufacturer(), screen.model()) if part
            )
            result.append({
                "name": screen.name(),
                "title": title or screen.name(),
                "builtin": Brightness._is_builtin(screen.name()),
            })
        return result

    @staticmethod
    def _is_builtin(name: str) -> bool:
        return bool(re.match(r"^(eDP|LVDS|DSI)", name or "", re.IGNORECASE))

    def _screen_outputs(self) -> list:
        """Экраны из QGuiApplication, если KWin/kscreen недоступен (GNOME)."""
        result = []
        for item in self._screens:
            if isinstance(item, dict):
                name = str(item.get("name", ""))
                title = str(item.get("title", ""))
                builtin = bool(item.get("builtin"))
            else:
                try:
                    name, title, builtin = item
                except (TypeError, ValueError):
                    continue
            if not name:
                continue
            result.append({
                "name": name,
                "title": title or name,
                "builtin": bool(builtin) or self._is_builtin(name),
                "hw": 100,
                "color_source": "",
                "color_icc": "",
                "backlight_device": "",
            })
        return result

    def _probe(self) -> list:
        """Выходы KWin/QScreen + DDC/CI; для встроенных — GNOME/Backlight/KWin."""
        outputs = self._kscreen_outputs()
        if not outputs:
            outputs = self._screen_outputs()
        ddc = self._ddc_displays() if self._ddc else {}
        ddc_by_key = {}
        for ddc_name, (number, model) in ddc.items():
            ddc_by_key.setdefault(
                self._connector_key(ddc_name), (ddc_name, number, model)
            )
        backlights = self._backlight_devices()
        gnome_brightness = (
            self._gnome_screen_brightness() if self._is_gnome else None
        )
        items = []
        seen = set()

        for out in outputs:
            name = out["name"]
            key = self._connector_key(name)
            builtin = bool(out.get("builtin")) or self._is_builtin(name)
            hw = int(out.get("hw", 100))
            title = out.get("title") or name

            if key in ddc_by_key:
                ddc_name, number, model = ddc_by_key[key]
                read = self._read_vcp(number, 10)
                if read:
                    hw = self._percent(read[0], read[1])
                    hw_max = read[1]
                else:
                    hw_max = 100
                contrast = self._read_vcp(number, 12)
                if contrast:
                    cval = self._percent(contrast[0], contrast[1])
                    cdef = cval
                    cmode = "ddc"
                    cmax = contrast[1]
                else:
                    cval = cdef = 100
                    cmode = "icc"
                    cmax = 100
                items.append({
                    "key": name,
                    "title": f"{model or title} · {name}",
                    "mode": "ddc",
                    "display": number,
                    "output": name,
                    "hw": hw,
                    "hw_max": hw_max,
                    "backend": "DDC/CI",
                    "contrast": cval,
                    "contrast_default": cdef,
                    "contrast_max": cmax,
                    "contrast_mode": cmode,
                    "color_source": out.get("color_source", "sRGB"),
                    "color_icc": out.get("color_icc", ""),
                    "backlight_device": out.get("backlight_device", ""),
                    "builtin": builtin,
                })
            else:
                # В ddcutil этого выхода нет — в I2C даже не стучимся.
                if builtin and gnome_brightness is not None:
                    mode = "gnome"
                    backend = "GNOME"
                    hw = gnome_brightness
                    backlight = ""
                elif builtin and backlights:
                    mode = "backlight"
                    backend = "Backlight"
                    hw = backlights[0]["percent"]
                    backlight = backlights[0]["device"]
                elif not self._is_gnome and (self._kscreenctl or self._kscreen):
                    mode = "kscreen"
                    backend = "KWin"
                    backlight = out.get("backlight_device", "")
                elif backlights and not builtin and not self._is_gnome:
                    mode = "kscreen"
                    backend = "KWin"
                    hw = backlights[0]["percent"]
                    backlight = backlights[0]["device"]
                else:
                    mode = "none"
                    backend = "нужен ddcutil" if not self._ddc else "нет DDC/CI"
                    backlight = ""
                items.append({
                    "key": name,
                    "title": title,
                    "mode": mode,
                    "display": 0,
                    "output": name,
                    "hw": hw,
                    "hw_max": 100,
                    "backend": backend,
                    "contrast": 100,
                    "contrast_default": 100,
                    "contrast_max": 100,
                    "contrast_mode": "icc",
                    "color_source": out.get("color_source", "sRGB"),
                    "color_icc": out.get("color_icc", ""),
                    "backlight_device": backlight,
                    "builtin": builtin,
                })
            seen.add(key)

        # DDC-мониторы, которых не оказалось среди выходов KWin/QScreen
        for name, (number, model) in ddc.items():
            key = self._connector_key(name)
            if key in seen:
                continue
            read = self._read_vcp(number, 10)
            hw = self._percent(read[0], read[1]) if read else 100
            hw_max = read[1] if read else 100
            contrast = self._read_vcp(number, 12)
            if contrast:
                cval = self._percent(contrast[0], contrast[1])
                cdef, cmode, cmax = cval, "ddc", contrast[1]
            else:
                cval = cdef = 100
                cmode, cmax = "icc", 100
            items.append({
                "key": name,
                "title": model or name,
                "mode": "ddc",
                "display": number,
                "output": "",
                "hw": hw,
                "hw_max": hw_max,
                "backend": "DDC/CI",
                "contrast": cval,
                "contrast_default": cdef,
                "contrast_max": cmax,
                "contrast_mode": cmode,
                "color_source": "sRGB",
                "color_icc": "",
                "backlight_device": "",
                "builtin": False,
            })
            seen.add(key)

        # Совсем без KWin/GNOME: хотя бы внутренняя подсветка
        if not items and backlights:
            backlight = backlights[0]
            items.append({
                "key": "backlight",
                "title": "Встроенный экран",
                "mode": "backlight",
                "display": 0,
                "output": "",
                "hw": backlight["percent"],
                "hw_max": 100,
                "backend": "Backlight",
                "contrast": 100,
                "contrast_default": 100,
                "contrast_max": 100,
                "contrast_mode": "icc",
                "color_source": "sRGB",
                "color_icc": "",
                "backlight_device": backlight["device"],
                "builtin": True,
            })
        return items

    def _kscreen_outputs(self) -> list:
        """Список выходов KWin с яркостью и исходным цветовым профилем."""
        if self._kscreenctl:
            r = self._run([self._kscreenctl, "list-outputs", "--json"], timeout=10)
            if r and r.returncode == 0:
                try:
                    data = json.loads(r.stdout)
                except Exception:
                    data = []
                result = []
                for out in data or []:
                    if not (out.get("enabled") and out.get("connected")):
                        continue
                    name = out.get("name", "")
                    if not name:
                        continue
                    try:
                        value = int(round(float(out.get("brightness", 1.0)) * 100))
                    except Exception:
                        value = 100
                    result.append({
                        "name": name,
                        "hw": max(0, min(100, value)),
                        "color_source": out.get("colorProfileSource", "sRGB"),
                        "color_icc": out.get("iccProfilePath", "") or "",
                        "backlight_device": "",
                    })
                if result:
                    return result

        if not self._kscreen:
            return []
        r = self._run([self._kscreen, "-j"], timeout=10)
        if not r or r.returncode != 0:
            return []
        try:
            data = json.loads(r.stdout)
        except Exception:
            return []
        result = []
        for out in data.get("outputs", []):
            if not (out.get("enabled") and out.get("connected")):
                continue
            name = out.get("name", "")
            if not name:
                continue
            try:
                value = int(round(float(out.get("brightness", 1.0)) * 100))
            except Exception:
                value = 100
            result.append({
                "name": name,
                "hw": max(0, min(100, value)),
                # kscreen-doctor -j не сообщает источник профиля
                "color_source": "",
                "color_icc": out.get("iccProfilePath", "") or "",
                "backlight_device": "",
            })
        return result

    def _backlight_devices(self) -> list:
        base = "/sys/class/backlight"
        try:
            names = sorted(os.listdir(base))
        except OSError:
            return []
        result = []
        for name in names:
            try:
                with open(os.path.join(base, name, "brightness"), encoding="ascii") as fh:
                    current = int(fh.read().strip())
                with open(os.path.join(base, name, "max_brightness"), encoding="ascii") as fh:
                    maximum = int(fh.read().strip())
            except (OSError, ValueError):
                continue
            if maximum <= 0:
                continue
            result.append({
                "device": name,
                "percent": max(0, min(100, int(round(current * 100 / maximum)))),
            })
        return result

    def _ddc_displays(self) -> dict:
        r = self._ddc_run(["--brief", "detect"], timeout=25)
        if not r or r.returncode != 0:
            return {}
        result = {}
        for block in re.split(r"(?m)^Display\s+", r.stdout)[1:]:
            number = re.match(r"(\d+)", block)
            connector = re.search(r"DRM connector:\s*(\S+)", block)
            model = re.search(r"Monitor:\s*(.+)", block)
            if not number or not connector:
                continue
            name = connector.group(1)
            if name.startswith("card") and "-" in name:
                name = name.split("-", 1)[1]
            if not name:
                continue
            title = ""
            if model:
                title = " ".join(
                    model.group(1).strip().strip(":").replace(":", " ").split()
                )
            result[name] = (int(number.group(1)), title)
        return result

    # ---------- GNOME: яркость встроенного экрана и ICC через colord ----------

    def _gdbus_call(self, *args, timeout: int = 6):
        if not self._gdbus_bin:
            return None
        return self._run([
            self._gdbus_bin, "call", "--session",
            "--dest", GNOME_POWER_DEST,
            "--object-path", GNOME_POWER_PATH,
            *args,
        ], timeout=timeout)

    def _gnome_screen_brightness(self):
        r = self._gdbus_call(
            "--method", "org.freedesktop.DBus.Properties.Get",
            GNOME_SCREEN_IFACE, "Brightness",
        )
        if not r or r.returncode != 0:
            return None
        m = re.search(r"-?\d+", r.stdout or "")
        if not m:
            return None
        return max(0, min(100, int(m.group(0))))

    def _apply_gnome_brightness(self, monitor: MonitorState, value: int) -> bool:
        if not self._is_gnome:
            return False
        r = self._gdbus_call(
            "--method", "org.freedesktop.DBus.Properties.Set",
            GNOME_SCREEN_IFACE, "Brightness", f"<int32 {int(value)}>",
        )
        return bool(r and r.returncode == 0)

    def _colormgr_run(self, args: list, timeout: int = 15):
        if not self._colormgr:
            return None
        return self._run([self._colormgr, *args], timeout=timeout)

    def _colormgr_device(self, output: str) -> str:
        r = self._colormgr_run(["find-device-by-property", "XRANDR_name", output])
        if not r or r.returncode != 0:
            return ""
        m = re.search(r"(?m)^Object Path:\s*(\S+)", r.stdout or "")
        return m.group(1) if m else ""

    def _colormgr_default_info(self, device: str):
        r = self._colormgr_run(["device-get-default-profile", device])
        if not r or r.returncode != 0:
            return "", ""
        text = r.stdout or ""
        pid = re.search(r"(?m)^Profile ID:\s*(\S+)", text)
        fname = re.search(r"(?m)^Filename:\s*(.+)$", text)
        return (
            pid.group(1) if pid else "",
            fname.group(1).strip() if fname else "",
        )

    @staticmethod
    def _is_our_icc(output: str, filename: str) -> bool:
        base = os.path.basename(filename or "")
        return bool(re.match(
            rf"^{re.escape(output)}-(?:\d+|\d+-\d+-[gk])\.icc$", base
        ))

    def _colormgr_edid_profile(self, output: str) -> str:
        """Находит исходный EDID-профиль монитора в colord."""
        r = self._colormgr_run(["find-device-by-property", "XRANDR_name", output])
        if not r or r.returncode != 0:
            return ""
        m = re.search(r"OutputEdidMd5=([0-9a-fA-F]+)", r.stdout or "")
        if not m:
            return ""
        data = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
        path = os.path.join(data, "icc", f"edid-{m.group(1).lower()}.icc")
        if not os.path.exists(path):
            return ""
        r = self._colormgr_run(["find-profile-by-filename", path])
        if not r or r.returncode != 0:
            return ""
        m = re.search(r"(?m)^Profile ID:\s*(\S+)", r.stdout or "")
        return m.group(1) if m else ""

    def _colormgr_original_profile(self, device: str, output: str) -> str:
        pid, filename = self._colormgr_default_info(device)
        if pid and self._is_our_icc(output, filename):
            edid = self._colormgr_edid_profile(output)
            if edid:
                return edid
        return pid

    @staticmethod
    def _remove_file(path: str) -> None:
        try:
            if path and os.path.exists(path):
                os.remove(path)
        except OSError:
            pass

    def _gnome_cleanup_icc(self, output: str) -> None:
        """Удаляет наши временные профили, оставшиеся после падения."""
        r = self._colormgr_run(["get-profiles"])
        if not r or r.returncode != 0:
            return
        for block in re.split(r"\n\s*\n", r.stdout or ""):
            pid = re.search(r"(?m)^Profile ID:\s*(\S+)", block)
            fname = re.search(r"(?m)^Filename:\s*(.+)$", block)
            if not pid or not fname:
                continue
            filename = fname.group(1).strip()
            if self._is_our_icc(output, filename):
                self._colormgr_run(["delete-profile", pid.group(1)])
                self._remove_file(filename)

    def _gnome_repair_colord(self, monitor: MonitorState) -> None:
        """Возвращает EDID-профиль, если прошлый запуск оставил наш ICC."""
        if not self._colormgr or not monitor.output:
            return
        device = self._colormgr_device(monitor.output)
        if not device:
            return
        pid, filename = self._colormgr_default_info(device)
        if pid and self._is_our_icc(monitor.output, filename):
            edid = self._colormgr_edid_profile(monitor.output)
            if edid:
                self._colormgr_run([
                    "device-make-profile-default", device, edid,
                ])
        self._gnome_cleanup_icc(monitor.output)
        # colord копирует импортированные профили в ~/.local/share/icc;
        # после падения там могли остаться осиротевшие файлы
        data = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
        icc_dir = os.path.join(data, "icc")
        try:
            for name in os.listdir(icc_dir):
                if self._is_our_icc(monitor.output, name):
                    try:
                        os.remove(os.path.join(icc_dir, name))
                    except OSError:
                        pass
        except OSError:
            pass

    def _gnome_set_icc(self, monitor: MonitorState, path: str) -> bool:
        """Применяет ICC-профиль через colord (GNOME)."""
        if not self._colormgr or not path or not monitor.output:
            return False
        device = monitor.colord_device or self._colormgr_device(monitor.output)
        if not device:
            return False
        if not monitor.original_profile_id:
            monitor.original_profile_id = self._colormgr_original_profile(
                device, monitor.output
            )
            monitor.colord_device = device
        r = self._colormgr_run(["import-profile", path])
        if not r or r.returncode != 0:
            return False
        m = re.search(r"(?m)^Profile ID:\s*(\S+)", r.stdout or "")
        if not m:
            return False
        pid = m.group(1)
        fname = re.search(r"(?m)^Filename:\s*(.+)$", r.stdout or "")
        filename = fname.group(1).strip() if fname else ""
        r = self._colormgr_run(["device-add-profile", device, pid])
        if not r or r.returncode != 0:
            self._colormgr_run(["delete-profile", pid])
            self._remove_file(filename)
            return False
        r = self._colormgr_run(["device-make-profile-default", device, pid])
        if not r or r.returncode != 0:
            self._colormgr_run(["delete-profile", pid])
            self._remove_file(filename)
            return False
        old = monitor.icc_profile_id
        old_file = monitor.icc_file
        monitor.icc_profile_id = pid
        monitor.icc_file = filename
        if old and old != pid:
            self._colormgr_run(["delete-profile", old])
            if old_file and old_file != filename:
                self._remove_file(old_file)
        return True

    def _gnome_restore_icc(self, monitor: MonitorState) -> None:
        if not monitor.colord_device:
            return
        if monitor.original_profile_id:
            self._colormgr_run([
                "device-make-profile-default",
                monitor.colord_device,
                monitor.original_profile_id,
            ])
        if monitor.icc_profile_id:
            self._colormgr_run(["delete-profile", monitor.icc_profile_id])
            monitor.icc_profile_id = ""
        if monitor.icc_file:
            self._remove_file(monitor.icc_file)
            monitor.icc_file = ""

    def _run(self, cmd: list, timeout: int = 10):
        try:
            return subprocess.run(
                cmd, capture_output=True, text=True, timeout=timeout,
            )
        except Exception as exc:  # noqa: BLE001
            _log("run failed", cmd, exc)
            return None

    def _ddc_run(self, args: list, timeout: int = 15):
        """Все вызовы ddcutil — под одним локом, с ретраями при занятой шине."""
        if not self._ddc:
            return None
        last = None
        for attempt in range(DDC_RETRIES):
            try:
                with self._ddc_lock:
                    r = subprocess.run(
                        [self._ddc, *args],
                        capture_output=True, text=True, timeout=timeout,
                    )
            except Exception as exc:  # noqa: BLE001
                last = exc
                if attempt < DDC_RETRIES - 1:
                    time.sleep(0.2 * (attempt + 1))
                    continue
                break
            if r.returncode == 0:
                return r
            text = f"{r.stdout}\n{r.stderr}".lower()
            busy = any(key in text for key in (
                "busy", "i2c", "lock", "eagain", "resource temporarily",
                "temporarily unavailable", "timeout", "retry",
            ))
            if busy and attempt < DDC_RETRIES - 1:
                time.sleep(0.25 * (attempt + 1))
                continue
            return r
        _log("ddc failed", args, last)
        return None

    def _read_vcp(self, display: int, code: int):
        r = self._ddc_run([
            "--display", str(display), "--brief", "getvcp", str(code),
        ])
        if not r or r.returncode != 0:
            return None
        m = re.search(rf"VCP\s+{code}\s+C\s+(\d+)\s+(\d+)", r.stdout)
        if m:
            return int(m.group(1)), int(m.group(2))
        return None

    def _ddc_write(self, display: int, code: int, percent: int, maximum: int) -> bool:
        maximum = max(1, int(maximum or 100))
        raw = max(0, min(maximum, int(round(percent * maximum / 100))))
        for _ in range(2):
            r = self._ddc_run([
                "--display", str(display), "--sleep-multiplier", "0.5",
                "setvcp", str(code), str(raw),
            ])
            if not r or r.returncode != 0:
                continue
            got = self._read_vcp(display, code)
            if got and abs(got[0] - raw) <= 1:
                return True
            time.sleep(0.1)
        return False

    def _apply_hw(self, monitor: MonitorState, value: int) -> None:
        if monitor.mode == "ddc" and self._ddc and not monitor.ddc_broken:
            if self._ddc_write(monitor.display, 10, value, monitor.hw_max):
                return
            monitor.ddc_failures += 1
            if monitor.ddc_failures >= 2:
                monitor.ddc_broken = True
                _log("DDC/CI недоступен, переключаюсь на GNOME/KWin/Backlight", monitor.key)

        if monitor.mode == "gnome" and self._apply_gnome_brightness(monitor, value):
            monitor.backend = "GNOME"
            self._emit_backend(monitor)
            return
        if self._apply_kscreen_brightness(monitor, value):
            monitor.backend = "KWin"
            self._emit_backend(monitor)
            return
        if self._apply_backlight(monitor, value):
            monitor.backend = "Backlight"
            monitor.mode = "backlight"
            self._emit_backend(monitor)
            return
        if monitor.mode == "none" and not self._ddc:
            self._fail("err_need_ddcutil")
        else:
            self._fail("err_brightness")

    def _apply_kscreen_brightness(self, monitor: MonitorState, value: int) -> bool:
        if not monitor.output:
            return False
        if self._kscreenctl:
            r = self._run([
                self._kscreenctl, monitor.output, "set-brightness", f"{value}%",
            ])
            if r and r.returncode == 0:
                return True
        if self._kscreen:
            r = self._run([
                self._kscreen, f"output.{monitor.output}.brightness.{value}",
            ])
            if r and r.returncode == 0:
                return True
        return False

    def _apply_backlight(self, monitor: MonitorState, value: int) -> bool:
        devices = self._backlight_devices()
        dev = monitor.backlight_device
        if not dev and devices:
            dev = devices[0]["device"]
        if not dev:
            return False
        if self._brightnessctl:
            cmd = [self._brightnessctl]
            if dev:
                cmd += ["-d", dev]
            cmd += ["set", f"{value}%"]
            r = self._run(cmd)
            if r and r.returncode == 0:
                monitor.backlight_device = dev
                return True
        path = os.path.join("/sys/class/backlight", dev)
        try:
            with open(os.path.join(path, "max_brightness"), encoding="ascii") as fh:
                maximum = int(fh.read().strip())
            raw = max(0, min(maximum, int(round(value * maximum / 100))))
            with open(os.path.join(path, "brightness"), "w", encoding="ascii") as fh:
                fh.write(str(raw))
            monitor.backlight_device = dev
            return True
        except (OSError, ValueError) as exc:
            _log("backlight write failed", dev, exc)
            return False

    def _apply_contrast(self, monitor: MonitorState, value: int) -> None:
        if monitor.contrast_mode == "ddc" and self._ddc and not monitor.ddc_broken:
            if self._ddc_write(monitor.display, 12, value, monitor.contrast_max):
                self._emit_backend(monitor)
                return
            monitor.contrast_mode = "icc"
            monitor.ddc_failures += 1
            self._fail("err_ddc_contrast")

        dim = monitor.dim if self._is_gnome else 0
        self._apply_icc_profile(monitor, value, dim)

    def _apply_dim(self, monitor: MonitorState, value: int) -> None:
        """Затемнение в GNOME — через гамма-LUT (VCGT), в KDE — оверлеем."""
        if not self._is_gnome:
            return
        contrast = 100 if monitor.contrast_mode == "ddc" else monitor.contrast
        self._apply_icc_profile(monitor, contrast, value)

    def _apply_icc_profile(self, monitor: MonitorState, contrast: int,
                           dim: int) -> None:
        if not monitor.output:
            self._fail("err_contrast_unavailable")
            return
        if self._is_gnome and not self._colormgr:
            self._fail("err_colord")
            return
        if not self._icc.available:
            self._fail("err_lcms")
            return
        if contrast >= 100 and dim <= 0:
            self._restore_icc(monitor)
            self._emit_backend(monitor)
            return

        path = self._icc.build(
            monitor.output, contrast, dim, gnome=self._is_gnome,
        )
        if not path:
            self._fail("err_icc_build")
            return
        if self._is_gnome:
            if monitor.icc_path == path and monitor.icc_profile_id:
                return
            applied = self._gnome_set_icc(monitor, path)
        else:
            applied = self._kscreen_set_icc(monitor.output, path)
        if applied:
            old = monitor.icc_path
            monitor.icc_path = path
            if old and old != path:
                self._icc.remove(old)
            self._emit_backend(monitor)
        else:
            self._icc.remove(path)
            self._fail("err_icc_apply")

    def _kscreen_set_icc(self, output: str, path: str) -> bool:
        if not path:
            return False
        if self._kscreenctl:
            r1 = self._run([self._kscreenctl, output, "set-icc-profile", path])
            r2 = self._run([
                self._kscreenctl, output, "set-color-profile-source", "ICC",
            ])
            if r1 and r1.returncode == 0 and r2 and r2.returncode == 0:
                return True
        if self._kscreen:
            for prop in ("iccprofile", "iccProfilePath"):
                r1 = self._run([
                    self._kscreen, f'output.{output}.{prop}."{path}"',
                ])
                if not r1 or r1.returncode != 0:
                    continue
                r2 = self._run([
                    self._kscreen, f"output.{output}.colorProfileSource.ICC",
                ])
                if r2 and r2.returncode == 0:
                    return True
        return False

    def _kscreen_source(self, output: str, source: str) -> bool:
        source = source or "sRGB"
        if self._kscreenctl:
            r = self._run([
                self._kscreenctl, output, "set-color-profile-source", source,
            ])
            if r and r.returncode == 0:
                return True
        if self._kscreen:
            r = self._run([
                self._kscreen, f"output.{output}.colorProfileSource.{source}",
            ])
            if r and r.returncode == 0:
                return True
        return False

    def _restore_icc(self, monitor: MonitorState) -> None:
        if self._is_gnome:
            self._gnome_restore_icc(monitor)
            if monitor.icc_path:
                self._icc.remove(monitor.icc_path)
                monitor.icc_path = ""
            return
        if not monitor.output:
            return
        if monitor.color_source == "ICC" and monitor.color_icc:
            self._kscreen_set_icc(monitor.output, monitor.color_icc)
        else:
            if monitor.color_source:
                self._kscreen_source(monitor.output, monitor.color_source)
            # убираем ссылку на наш временный профиль, чтобы не остался битый путь
            if self._kscreenctl:
                self._run([self._kscreenctl, monitor.output, "set-icc-profile", ""])
            elif self._kscreen:
                self._run([
                    self._kscreen,
                    f'output.{monitor.output}.iccprofile.""',
                ])
        if monitor.icc_path:
            self._icc.remove(monitor.icc_path)
            monitor.icc_path = ""

    def _backend_text(self) -> str:
        monitor = self._current()
        if monitor is None:
            return self._t("st_searching")
        if monitor.mode == "ddc":
            text = (
                self._t("st_ddc")
                if monitor.contrast_mode == "ddc"
                else self._t("st_ddc_icc")
            )
        elif monitor.mode == "gnome":
            text = self._t("st_gnome")
        elif monitor.mode == "backlight":
            text = self._t("st_backlight")
        elif monitor.mode == "none":
            text = (
                self._t("st_need_ddcutil") if not self._ddc
                else self._t("st_no_ddc")
            )
        else:
            text = self._t("st_kwin")
        if len(self._monitors) > 1:
            text += self._t("st_monitors", n=len(self._monitors))
        return text

    def _emit_backend(self, monitor: MonitorState) -> None:
        if self._current() is monitor:
            self._statusSet.emit(self._backend_text())

    def overlay_opacity(self, screen_name: str) -> float:
        """Затемнение экрана в долях 0..1."""
        monitor = None
        for item in self._monitors:
            if item.output == screen_name:
                monitor = item
                break
        if monitor is None and len(self._monitors) == 1:
            monitor = self._monitors[0]
        if monitor is None:
            return 0.0
        return monitor.dim / 100.0

    def _on_detected(self, items: list) -> None:
        if not items:
            if self._is_gnome and not self._ddc:
                self._set_status("st_not_found_ddc")
            else:
                self._set_status("st_not_found")
            return

        current_key = self._current().key if self._current() else ""
        new = [
            MonitorState(
                str(item.get("key", "")),
                str(item.get("title", "")),
                item.get("mode"),
                int(item.get("display", 0)),
                str(item.get("output", "")),
                int(item.get("hw", 100)),
                str(item.get("backend", "")),
                int(item.get("hw_max", 100)),
                int(item.get("contrast", 100)),
                int(item.get("contrast_default", 100)),
                int(item.get("contrast_max", 100)),
                str(item.get("contrast_mode", "icc")),
                str(item.get("color_source", "sRGB")),
                str(item.get("color_icc", "")),
                str(item.get("backlight_device", "")),
                bool(item.get("builtin", False)),
            )
            for item in items
        ]

        # после падения прошлого запуска могли остаться наши ICC-профили
        if self._is_gnome and not self._colord_repaired:
            for monitor in new:
                if monitor.output:
                    self._gnome_repair_colord(monitor)
            self._colord_repaired = True

        # затемнение — программное состояние, его не сбрасываем при обновлении
        old_by_key = {m.key: m for m in self._monitors if m.key}
        old = self._monitors[0] if self._monitors else None
        for monitor in new:
            prev = old_by_key.get(monitor.key)
            if prev is not None:
                monitor.dim = prev.dim
                # контраст и ICC-состояние тоже переживают обновление списка,
                # иначе профиль останется в colord, а приложение о нём забудет
                monitor.contrast = prev.contrast
                monitor.contrast_mode = prev.contrast_mode
                monitor.icc_path = prev.icc_path
                monitor.icc_file = prev.icc_file
                monitor.icc_profile_id = prev.icc_profile_id
                monitor.colord_device = prev.colord_device
                monitor.original_profile_id = prev.original_profile_id
                monitor.ddc_failures = prev.ddc_failures
                monitor.ddc_broken = prev.ddc_broken
            elif old is not None and old.mode is None and self._touched:
                monitor.dim = old.dim
        # команды, отданные до определения монитора (CLI при старте)
        for kind, value in self._pre.items():
            if kind == "hw":
                new[0].hw = value
            elif kind == "contrast":
                new[0].contrast = value
            self._queue(new[0].key, kind, value)
        self._pre.clear()

        self._monitors = new
        self._index = 0
        if current_key:
            for index, monitor in enumerate(new):
                if monitor.key == current_key:
                    self._index = index
                    break
        self.monitorsChanged.emit()
        self.monitorIndexChanged.emit()
        self.monitorChanged.emit()
        self.hwChanged.emit()
        self.dimChanged.emit()
        self.contrastChanged.emit()
        self._statusSet.emit(self._backend_text())

    def _on_status(self, text: str) -> None:
        if text != self._status:
            self._status = text
            self.statusChanged.emit()

    def _on_apply_failed(self, text: str) -> None:
        self._on_status(text)
        # через несколько секунд возвращаем в статус активный бэкенд
        QTimer.singleShot(4000, lambda: self._statusSet.emit(self._backend_text()))


class AyatanaTray:
    """Иконка в лотке Plasma через StatusNotifierItem (libayatana-appindicator).

    QSystemTrayIcon на Wayland не регистрируется, поэтому используем
    библиотеку, которую Plasma поддерживает нативно.
    """

    def __init__(self, on_show, on_reset, on_quit, labels=None) -> None:
        import gi

        gi.require_version("Gtk", "3.0")
        gi.require_version("AyatanaAppIndicator3", "0.1")
        from gi.repository import AyatanaAppIndicator3, GLib, Gtk

        labels = labels or {}
        title = labels.get("title", "Brightness+")

        self._indicator = AyatanaAppIndicator3.Indicator.new(
            APP_ID,
            "brightness-plus",
            AyatanaAppIndicator3.IndicatorCategory.APPLICATION_STATUS,
        )
        self._indicator.set_status(AyatanaAppIndicator3.IndicatorStatus.ACTIVE)
        self._indicator.set_title(title)

        menu = Gtk.Menu()
        self._info = Gtk.MenuItem(label=title)
        self._info.set_sensitive(False)
        menu.append(self._info)
        menu.append(Gtk.SeparatorMenuItem())

        def add(label: str, callback) -> object:
            entry = Gtk.MenuItem(label=label)
            entry.connect("activate", lambda _w: callback())
            menu.append(entry)
            return entry

        self._open_item = add(labels.get("open", "Open"), on_show)
        self._reset_item = add(labels.get("reset", "Reset"), on_reset)
        self._quit_item = add(labels.get("quit", "Quit"), on_quit)

        menu.show_all()
        self._menu = menu
        self._indicator.set_menu(menu)

        # libayatana-appindicator живёт в GLib-контексте, который Qt сам
        # не обслуживает: аккуратно подкачиваем его события.
        self._glib = GLib.MainContext.default()
        self._timer = QTimer()
        self._timer.setInterval(25)
        self._timer.timeout.connect(self._pump)
        self._timer.start()

    def _pump(self) -> None:
        for _ in range(20):
            if not self._glib.pending():
                return
            self._glib.iteration(False)

    def set_labels(self, labels: dict) -> None:
        try:
            self._indicator.set_title(labels.get("title", "Brightness+"))
            self._info.set_label(labels.get("title", "Brightness+"))
            self._open_item.set_label(labels.get("open", "Open"))
            self._reset_item.set_label(labels.get("reset", "Reset"))
            self._quit_item.set_label(labels.get("quit", "Quit"))
        except Exception:
            pass

    def set_text(self, text: str) -> None:
        try:
            self._indicator.set_title(text)
            self._info.set_label(text)
        except Exception:
            pass


def _prefer_adwaita_decorations(desktop_mode: str) -> None:
    """В GNOME включаем Adwaita-заголовок окна для Qt/Wayland, если он есть.

    Без этого Qt рисует свой «брадентный» заголовок, который в GNOME
    выглядит чужеродно. Если плагина нет, Qt сам откатится на запасной.
    """
    desktop = (
        os.environ.get("XDG_CURRENT_DESKTOP", "")
        + " " + os.environ.get("XDG_SESSION_DESKTOP", "")
    ).lower()
    if desktop_mode == "gnome" or (desktop_mode == "auto" and "gnome" in desktop):
        os.environ.setdefault("QT_WAYLAND_DECORATION", "adwaita")


def main() -> int:
    if len(sys.argv) == 2 and sys.argv[1] in ("--version", "-V", "version"):
        print(f"brightness-plus {__version__}")
        return 0

    QQuickWindow.setDefaultAlphaBuffer(True)
    QGuiApplication.setDesktopFileName(APP_ID)

    config = _load_config()
    desktop_mode = str(config.get("desktop") or "auto")
    _prefer_adwaita_decorations(desktop_mode)
    language = str(config.get("language") or "")
    if language not in i18n.LANGUAGE_CODES:
        language = i18n.detect_language()
    app_title = i18n.translate(language, "app_title")

    app = QGuiApplication(sys.argv)
    app.setApplicationName(app_title)
    app.setApplicationDisplayName(app_title)
    app.setOrganizationName("brightness-plus")
    app.setQuitOnLastWindowClosed(True)

    command = " ".join(sys.argv[1:]).strip()
    socket_name = f"{APP_ID}-{os.getuid()}"

    # уже запущено? — передаём команду и выходим
    probe = QLocalSocket()
    probe.connectToServer(socket_name)
    if probe.waitForConnected(1000):
        probe.write((command or "show").encode("utf-8"))
        probe.flush()
        probe.waitForBytesWritten(500)
        probe.disconnectFromServer()
        return 0

    screens = Brightness._collect_screens()
    backend = Brightness(screens, desktop_mode=desktop_mode, language=language)

    engine = QQmlApplicationEngine()

    def _qml_warnings(warnings) -> None:
        for item in warnings:
            print("QML:", item.toString(), file=sys.stderr, flush=True)

    engine.warnings.connect(_qml_warnings)
    engine.addImportPath(QML_DIR)
    engine.rootContext().setContextProperty("backend", backend)
    engine.load(os.path.join(HERE, backend.ui_file()))
    if not engine.rootObjects():
        return 1

    window = engine.rootObjects()[0]
    backend.attachWindow(window)
    icon = QIcon.fromTheme("brightness-plus")
    if icon.isNull():
        icon = QIcon.fromTheme("brightness-high")
    if not icon.isNull():
        window.setIcon(icon)

    # ---------- программное затемнение: по одному слою на экран ----------
    overlay_component = None
    overlay_layer_shell = False
    # В GNOME затемнение делается гамма-LUT через colord: Mutter не умеет
    # zwlr_layer_shell, а обычное полноэкранное окно может оказаться под
    # другими окнами и не давать видимого эффекта.
    qml_names = () if backend.isGnome else ("Overlay.qml", "OverlayGnome.qml")
    for qml_name in qml_names:
        component = QQmlComponent(engine, os.path.join(HERE, qml_name))
        if component.isReady():
            overlay_component = component
            overlay_layer_shell = qml_name == "Overlay.qml"
            _log("overlay:", qml_name)
            break
        _log("overlay", qml_name, "недоступен:", component.errorString())
    if backend.isGnome:
        _log("overlay: выключен в GNOME, затемнение через VCGT")
    overlays = []  # (имя экрана, элемент)

    def update_overlays() -> None:
        if overlay_component is None:
            return
        for screen_name, item in overlays:
            dim = backend.overlay_opacity(screen_name)
            item.setProperty("dimOpacity", dim)
            if overlay_layer_shell:
                item.setVisible(dim > 0)
            elif dim > 0:
                if not item.isVisible():
                    item.showFullScreen()
            elif item.isVisible():
                item.hide()
            _log("overlay", screen_name, "dim", dim, "visible", item.isVisible(),
                 item.width(), item.height())

    def rebuild_overlays() -> None:
        if overlay_component is None:
            return
        for _, old in overlays:
            try:
                old.setVisible(False)
                old.close()
                old.deleteLater()
            except Exception:
                pass
        overlays.clear()
        for screen in app.screens():
            item = overlay_component.create()
            if item is None:
                continue
            # На GNOME (обычное окно) платформенное окно нужно создать до
            # setScreen: иначе Qt выбирает экран по курсору и затемнение
            # оказывается не на том мониторе. Для layer-shell KDE не трогаем.
            if not overlay_layer_shell:
                try:
                    item.create()
                except Exception as exc:
                    _log("overlay create error", exc)
            try:
                item.setScreen(screen)
            except Exception:
                pass
            try:
                geometry = screen.geometry()
                item.setWidth(geometry.width())
                item.setHeight(geometry.height())
            except Exception:
                pass
            item.setVisible(False)
            overlays.append((screen.name(), item))
        update_overlays()

    rebuild_overlays()
    backend.dimChanged.connect(update_overlays)
    backend.monitorsChanged.connect(update_overlays)

    def screens_changed(_screen=None) -> None:
        QTimer.singleShot(0, rebuild_overlays)
        QTimer.singleShot(0, backend.refresh)

    app.screenAdded.connect(screens_changed)
    app.screenRemoved.connect(screens_changed)

    # ---------- окно ----------
    def show_window() -> None:
        # show() не снимает минимизацию на Wayland — принудительно возвращаем окно
        window.showNormal()
        window.raise_()
        window.requestActivate()

    def quit_app() -> None:
        # обработчик закрытия в QML отменяет закрытие, пока включён трей;
        # для выхода разрешаем его, иначе Qt отменит quit().
        backend.setAllowClose(True)
        app.quit()

    # ---------- трей ----------
    def tray_labels() -> dict:
        def tr(key: str) -> str:
            return i18n.translate(backend.language, key)
        return {
            "title": tr("app_title"),
            "open": tr("tray_open"),
            "reset": tr("tray_reset"),
            "quit": tr("tray_quit"),
            "contrast": tr("tray_contrast"),
            "dim": tr("tray_dim"),
        }

    tray = None
    try:
        tray = AyatanaTray(
            show_window, backend.reset, quit_app, tray_labels()
        )
    except Exception as exc:
        _log("трей недоступен:", exc)

    if tray is not None:
        backend.setTrayAvailable(True)
        app.setQuitOnLastWindowClosed(False)

        def update_tray() -> None:
            labels = tray_labels()
            tray.set_labels(labels)
            name = backend.monitor
            prefix = f"{labels['title']} · {name} · " if name else (
                f"{labels['title']} · "
            )
            tray.set_text(
                prefix
                + f"{backend.hw}% · {labels['contrast']} {backend.contrast}%"
                + f" · {labels['dim']} {backend.dim}%"
            )

        def update_tray_text() -> None:
            name = backend.monitor
            title = i18n.translate(backend.language, "app_title")
            prefix = f"{title} · {name} · " if name else f"{title} · "
            tray.set_text(
                prefix
                + f"{backend.hw}% · "
                + f"{i18n.translate(backend.language, 'tray_contrast')} "
                + f"{backend.contrast}% · "
                + f"{i18n.translate(backend.language, 'tray_dim')} "
                + f"{backend.dim}%"
            )

        backend.hwChanged.connect(update_tray_text)
        backend.dimChanged.connect(update_tray_text)
        backend.contrastChanged.connect(update_tray_text)
        backend.monitorChanged.connect(update_tray_text)
        backend.monitorsChanged.connect(update_tray_text)
        backend.languageChanged.connect(update_tray)
        update_tray()

    # ---------- команды ----------
    def execute(cmd: str) -> None:
        parts = cmd.split()
        if not parts:
            show_window()
            return
        name = parts[0].lower()
        _log("execute", repr(cmd))
        try:
            if name in ("show", "open"):
                show_window()
            elif name == "set" and len(parts) > 1:
                backend.setHw(int(float(parts[1])))
            elif name == "contrast" and len(parts) > 1:
                backend.setContrast(int(float(parts[1])))
            elif name == "dim" and len(parts) > 1:
                backend.setDim(int(float(parts[1])))
            elif name in ("up", "down", "brighter", "darker"):
                step = int(parts[1]) if len(parts) > 1 else 5
                delta = step if name in ("up", "brighter") else -step
                backend.setHw(backend.hw + delta)
            elif name == "reset":
                backend.reset()
            elif name == "monitor" and len(parts) > 1:
                backend.selectMonitor(int(float(parts[1])) - 1)
            elif name in ("powerdevil", "kick"):
                backend.restartPowerDevil()
            elif name in ("refresh", "reprobe"):
                backend.refresh()
            elif name == "lang" and len(parts) > 1:
                backend.setLanguage(parts[1])
            elif name == "desktop" and len(parts) > 1:
                backend.setDesktopMode(parts[1])
            elif name == "hide":
                window.hide()
            elif name == "quit":
                QTimer.singleShot(0, quit_app)
        except ValueError:
            pass

    # ---------- единственный экземпляр ----------
    QLocalServer.removeServer(socket_name)
    server = QLocalServer()
    server.setSocketOptions(QLocalServer.UserAccessOption)
    server.listen(socket_name)

    def on_new_connection() -> None:
        while server.hasPendingConnections():
            connection = server.nextPendingConnection()

            def handle(conn=connection) -> None:
                text = bytes(conn.readAll()).decode("utf-8", "replace").strip()
                if text:
                    execute(text)

            connection.readyRead.connect(handle)
            connection.disconnected.connect(connection.deleteLater)
            # данные могли прийти до подключения сигнала — забираем сразу
            if connection.bytesAvailable() > 0:
                handle()

    server.newConnection.connect(on_new_connection)

    def restart_app() -> None:
        """Перезапускает приложение после смены режима рабочего стола."""
        _log("restart requested")
        backend.cleanup()
        try:
            server.close()
            QLocalServer.removeServer(socket_name)
        except Exception:
            pass
        try:
            os.execv(
                sys.executable,
                [sys.executable, os.path.abspath(sys.argv[0])] + sys.argv[1:],
            )
        except OSError as exc:
            _log("restart failed:", exc)
            backend.setAllowClose(True)
            app.quit()

    backend.restartRequested.connect(restart_app)

    # ---------- стартовое состояние ----------
    auto_hide = bool(command) and command.split()[0].lower() in (
        "set", "contrast", "dim", "up", "down", "brighter", "darker", "reset",
        "monitor", "powerdevil", "kick", "refresh", "reprobe", "hide", "quit",
        "autostart", "lang", "desktop",
    )
    if not auto_hide:
        show_window()
    if command:
        execute(command)

    app.aboutToQuit.connect(backend.cleanup)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
