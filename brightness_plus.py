#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Яркость+ — лёгкая утилита яркости для KDE Plasma 6 Wayland.

  * яркость монитора напрямую через DDC/CI (ddcutil), с запасным
    вариантом через KWin (kscreen-doctor / kscreenctl) или подсветку
    (/sys/class/backlight, brightnessctl);
  * дополнительное программное затемнение через wayland-слой
    (zwlr_layer_shell) — можно уйти ниже минимальной яркости монитора,
    то есть затемнить сильнее, чем позволяет штатный ползунок KDE;
  * контраст: DDC/CI (VCP 12) для внешних мониторов и программная
    ICC-кривая для ноутбуков и экранов без DDC/CI.

CLI (для глобальных сочетаний клавиш):
    brightness-plus show
    brightness-plus set 40        # яркость монитора, 0..100
    brightness-plus contrast 70   # контрастность, 0..100
    brightness-plus dim 60        # доп. затемнение, 0..90
    brightness-plus up [N] / down [N]
    brightness-plus reset
    brightness-plus monitor 2     # выбрать монитор (1..N)
    brightness-plus powerdevil    # перезапустить plasma-powerdevil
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

APP_ID = "brightness-plus"
__version__ = "1.1.0"
HERE = os.path.dirname(os.path.abspath(__file__))
QML_DIR = "/usr/lib/qt6/qml"  # системные QML-модули (Kirigami, layer-shell)

MAX_DIM = 90  # % черного в программном затемнении
DEBOUNCE = 0.18  # секунд: пауза перед записью в DDC/CI
DDC_RETRIES = 3

_DEBUG = bool(os.environ.get("BRIGHTNESS_PLUS_DEBUG"))


def _log(*args) -> None:
    if _DEBUG:
        print("[brightness+]", *args, flush=True)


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

    def build(self, output: str, contrast: int) -> str:
        """Создаёт профиль под указанный контраст 0..100 и возвращает путь."""
        if self._lib is None:
            return ""
        contrast = max(0, min(100, int(contrast)))
        safe = re.sub(r"[^A-Za-z0-9_.-]+", "_", output) or "display"
        path = os.path.join(self._workdir(), f"{safe}-{contrast}.icc")
        if os.path.exists(path):
            return path

        n = 1024
        c = contrast / 100.0
        # 100 % — нейтральная sRGB-кривая, меньше — сжатие диапазона.
        slope = max(0.02, c)
        offset = (1.0 - slope) / 2.0
        trc = []
        vcgt = []
        for i in range(n):
            x = i / (n - 1)
            # Профиль описывает более контрастный дисплей, поэтому KWin
            # выдаёт сжатые коды — визуальный контраст падает.
            y = ((x ** 2.2) - offset) / slope
            trc.append(max(0, min(65535, int(round(y * 65535)))))
            vcgt.append(max(0, min(65535, int(round((offset + slope * x) * 65535)))))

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

            # Apple VCGT: прямая компрессия диапазона на уровне LUT видеокарты.
            data = bytearray(b"vcgt" + b"\x00" * 4)
            data += struct.pack(">III", 0x00010000, 0, 0x00010000)
            data += struct.pack(">I", n)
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
                 color_icc: str = "", backlight_device: str = "") -> None:
        self.key = key
        self.title = title
        self.mode = mode          # "ddc" | "kscreen" | "backlight" | None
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
        self.icc_path = ""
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

    _detected = Signal(object)
    _statusSet = Signal(str)
    _applyFailed = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self._monitors: list[MonitorState] = [
            MonitorState("", "поиск монитора…", None)
        ]
        self._index = 0
        self._status = "поиск монитора…"
        self._ddc = shutil.which("ddcutil")
        self._kscreen = shutil.which("kscreen-doctor")
        self._kscreenctl = shutil.which("kscreenctl")
        self._brightnessctl = shutil.which("brightnessctl")
        self._tray = False
        self._allow_close = False
        self._window = None
        self._autostart = os.path.exists(self._autostart_path())
        self._icc = IccCurve()
        self._quitting = False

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
        return (
            "[Desktop Entry]\n"
            "Type=Application\n"
            "Name=Яркость+\n"
            "Comment=Яркость+ — автозапуск при входе в систему\n"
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
            self._statusSet.emit(f"автозапуск: {exc}")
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
        _log("setHw", value)
        monitor = self._current()
        if monitor is None:
            return
        self._touched = True
        if value != monitor.hw:
            monitor.hw = value
            self.hwChanged.emit()
        self._queue(monitor.key, "hw", value)

    @Slot(int)
    def setContrast(self, value: int) -> None:
        value = max(0, min(100, int(value)))
        monitor = self._current()
        if monitor is None:
            return
        self._touched = True
        _log("setContrast", value)
        if value != monitor.contrast:
            monitor.contrast = value
            self.contrastChanged.emit()
        self._queue(monitor.key, "contrast", value)

    @Slot(int)
    def setDim(self, value: int) -> None:
        value = max(0, min(MAX_DIM, int(value)))
        monitor = self._current()
        if monitor is None:
            return
        self._touched = True
        _log("setDim", value)
        if value != monitor.dim:
            monitor.dim = value
            self.dimChanged.emit()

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
    def restartPowerDevil(self) -> None:
        """Перезапускает plasma-powerdevil, если яркость залипла."""
        previous = self._status
        self._statusSet.emit("перезапускаю PowerDevil…")

        def restore() -> None:
            if self._status.startswith(("PowerDevil", "перезапускаю PowerDevil")):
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
                self._statusSet.emit(f"PowerDevil: {exc}")
                return
            if res.returncode == 0:
                self._statusSet.emit("PowerDevil перезапущен")
            else:
                lines = (res.stderr or res.stdout or "").strip().splitlines()
                reason = lines[-1] if lines else f"код {res.returncode}"
                self._statusSet.emit(f"PowerDevil: {reason}")

        threading.Thread(target=run, daemon=True).start()
        QTimer.singleShot(6000, restore)

    # ---------- фоновая часть ----------

    def _worker(self) -> None:
        _log("worker start")
        try:
            items = self._probe()
            self._detected.emit(items)
        except Exception as exc:  # noqa: BLE001
            _log("probe failed", exc)
            self._statusSet.emit("нет доступа к монитору")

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

    # ---------- поиск мониторов и бэкендов ----------

    @staticmethod
    def _percent(value: int, maximum: int) -> int:
        maximum = max(1, int(maximum or 100))
        return max(0, min(100, int(round(int(value) * 100 / maximum))))

    def _probe(self) -> list:
        """KWin-выходы + DDC/CI; для eDP и экранов без DDC — KWin/Backlight."""
        outputs = self._kscreen_outputs()
        ddc = self._ddc_displays() if self._ddc else {}
        backlights = self._backlight_devices()
        items = []
        seen = set()

        for out in outputs:
            name = out["name"]
            hw = int(out.get("hw", 100))
            if name in ddc:
                number, model = ddc[name]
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
                    "title": f"{model} · {name}" if model else name,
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
                })
            else:
                # В ddcutil этого выхода нет — в I2C даже не стучимся.
                if not (self._kscreenctl or self._kscreen) and backlights:
                    mode = "backlight"
                    backend = "Backlight"
                    hw = backlights[0]["percent"]
                    backlight = backlights[0]["device"]
                else:
                    mode = "kscreen"
                    backend = "KWin"
                    backlight = out.get("backlight_device", "")
                items.append({
                    "key": name,
                    "title": name,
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
                })
            seen.add(name)

        # DDC-мониторы, которых не оказалось среди выходов KWin
        for name, (number, model) in ddc.items():
            if name in seen:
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
            })

        # Совсем без KWin: хотя бы внутренняя подсветка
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
                _log("DDC/CI недоступен, переключаюсь на KWin/Backlight", monitor.key)

        if self._apply_kscreen_brightness(monitor, value):
            monitor.backend = "KWin"
            self._emit_backend(monitor)
            return
        if self._apply_backlight(monitor, value):
            monitor.backend = "Backlight"
            monitor.mode = "backlight"
            self._emit_backend(monitor)
            return
        self._applyFailed.emit("не удалось изменить яркость")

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
            self._applyFailed.emit("DDC/CI: контраст недоступен, включаю ICC")

        if not monitor.output:
            self._applyFailed.emit("контраст недоступен")
            return
        if not self._icc.available:
            self._applyFailed.emit("ICC-профиль недоступен (нет liblcms2)")
            return
        if value >= 100:
            self._restore_icc(monitor)
            self._emit_backend(monitor)
            return

        path = self._icc.build(monitor.output, value)
        if not path:
            self._applyFailed.emit("не удалось создать ICC-профиль")
            return
        if self._kscreen_set_icc(monitor.output, path):
            old = monitor.icc_path
            monitor.icc_path = path
            if old and old != path:
                self._icc.remove(old)
            self._emit_backend(monitor)
        else:
            self._icc.remove(path)
            self._applyFailed.emit("не удалось применить ICC-профиль")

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
            return "поиск монитора…"
        if monitor.mode == "ddc":
            text = "DDC/CI" if monitor.contrast_mode == "ddc" else "DDC/CI + ICC"
        elif monitor.mode == "backlight":
            text = "Backlight"
        else:
            text = "KWin"
        if len(self._monitors) > 1:
            text += f" · {len(self._monitors)} мон."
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
            self._statusSet.emit("монитор не найден")
            return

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
            )
            for item in items
        ]

        old = self._monitors[0] if self._monitors else None
        if old is not None and old.mode is None and self._touched:
            new[0].dim = old.dim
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

    def __init__(self, on_show, on_reset, on_quit) -> None:
        import gi

        gi.require_version("Gtk", "3.0")
        gi.require_version("AyatanaAppIndicator3", "0.1")
        from gi.repository import AyatanaAppIndicator3, GLib, Gtk

        self._indicator = AyatanaAppIndicator3.Indicator.new(
            APP_ID,
            "brightness-plus",
            AyatanaAppIndicator3.IndicatorCategory.APPLICATION_STATUS,
        )
        self._indicator.set_status(AyatanaAppIndicator3.IndicatorStatus.ACTIVE)
        self._indicator.set_title("Яркость+")

        menu = Gtk.Menu()
        self._info = Gtk.MenuItem(label="Яркость+")
        self._info.set_sensitive(False)
        menu.append(self._info)
        menu.append(Gtk.SeparatorMenuItem())

        def add(label: str, callback) -> None:
            entry = Gtk.MenuItem(label=label)
            entry.connect("activate", lambda _w: callback())
            menu.append(entry)

        add("Открыть", on_show)
        add("Сброс", on_reset)
        add("Выход", on_quit)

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

    def set_text(self, text: str) -> None:
        try:
            self._indicator.set_title(text)
            self._info.set_label(text)
        except Exception:
            pass


def main() -> int:
    if len(sys.argv) == 2 and sys.argv[1] in ("--version", "-V", "version"):
        print(f"brightness-plus {__version__}")
        return 0

    QQuickWindow.setDefaultAlphaBuffer(True)
    QGuiApplication.setDesktopFileName(APP_ID)

    app = QGuiApplication(sys.argv)
    app.setApplicationName("Яркость+")
    app.setApplicationDisplayName("Яркость+")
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

    backend = Brightness()

    engine = QQmlApplicationEngine()

    def _qml_warnings(warnings) -> None:
        for item in warnings:
            print("QML:", item.toString(), file=sys.stderr, flush=True)

    engine.warnings.connect(_qml_warnings)
    engine.addImportPath(QML_DIR)
    engine.rootContext().setContextProperty("backend", backend)
    engine.load(os.path.join(HERE, "Main.qml"))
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
    overlay_component = QQmlComponent(engine, os.path.join(HERE, "Overlay.qml"))
    overlays = []  # (имя экрана, элемент)

    def update_overlays() -> None:
        for screen_name, item in overlays:
            dim = backend.overlay_opacity(screen_name)
            item.setProperty("dimOpacity", dim)
            item.setVisible(dim > 0)

    def rebuild_overlays() -> None:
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
            try:
                item.setScreen(screen)
            except Exception:
                pass
            item.setVisible(False)
            overlays.append((screen.name(), item))
        update_overlays()

    rebuild_overlays()
    backend.dimChanged.connect(update_overlays)
    backend.monitorsChanged.connect(update_overlays)
    app.screenAdded.connect(lambda _s: QTimer.singleShot(0, rebuild_overlays))
    app.screenRemoved.connect(lambda _s: QTimer.singleShot(0, rebuild_overlays))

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
    tray = None
    try:
        tray = AyatanaTray(show_window, backend.reset, quit_app)
    except Exception as exc:
        _log("трей недоступен:", exc)

    if tray is not None:
        backend.setTrayAvailable(True)
        app.setQuitOnLastWindowClosed(False)

        def update_tray() -> None:
            name = backend.monitor
            prefix = f"Яркость+ · {name} · " if name else "Яркость+ · "
            tray.set_text(
                prefix
                + f"{backend.hw}% · контраст {backend.contrast}%"
                + f" · затемнение {backend.dim}%"
            )

        backend.hwChanged.connect(update_tray)
        backend.dimChanged.connect(update_tray)
        backend.contrastChanged.connect(update_tray)
        backend.monitorChanged.connect(update_tray)
        backend.monitorsChanged.connect(update_tray)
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

    # ---------- стартовое состояние ----------
    auto_hide = bool(command) and command.split()[0].lower() in (
        "set", "contrast", "dim", "up", "down", "brighter", "darker", "reset",
        "monitor", "powerdevil", "kick", "hide", "quit", "autostart",
    )
    if not auto_hide:
        show_window()
    if command:
        execute(command)

    app.aboutToQuit.connect(backend.cleanup)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
