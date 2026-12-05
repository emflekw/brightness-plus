#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Яркость+ — лёгкая утилита яркости для KDE Plasma 6 Wayland.

  * яркость монитора напрямую через DDC/CI (ddcutil), с запасным
    вариантом через KWin (kscreen-doctor);
  * дополнительное программное затемнение через wayland-слой
    (zwlr_layer_shell) — можно уйти ниже минимальной яркости монитора,
    то есть затемнить сильнее, чем позволяет штатный ползунок KDE.

CLI (для глобальных сочетаний клавиш):
    brightness-plus show
    brightness-plus set 40      # яркость монитора, 0..100
    brightness-plus dim 60      # доп. затемнение, 0..90
    brightness-plus boost 25    # доп. подсветка, 0..50
    brightness-plus up [N] / down [N]
    brightness-plus reset
    brightness-plus monitor 2   # выбрать монитор (1..N)
    brightness-plus powerdevil  # перезапустить plasma-powerdevil
    brightness-plus quit
"""

import json
import os
import re
import shutil
import subprocess
import sys
import threading

from PySide6.QtCore import Property, QObject, QTimer, Signal, Slot
from PySide6.QtGui import QGuiApplication, QIcon
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtQml import QQmlApplicationEngine, QQmlComponent
from PySide6.QtQuick import QQuickWindow

APP_ID = "brightness-plus"
__version__ = "1.0.0"
HERE = os.path.dirname(os.path.abspath(__file__))
QML_DIR = "/usr/lib/qt6/qml"  # системные QML-модули (Kirigami, layer-shell)

MAX_DIM = 90  # % черного в программном затемнении
MAX_BOOST = 50  # % белого в программной подсветке

_DEBUG = bool(os.environ.get("BRIGHTNESS_PLUS_DEBUG"))


def _log(*args) -> None:
    if _DEBUG:
        print("[brightness+]", *args, flush=True)


class MonitorState:
    """Состояние одного монитора."""

    def __init__(self, key: str, title: str, mode, display: int = 0,
                 output: str = "", hw: int = 100) -> None:
        self.key = key
        self.title = title
        self.mode = mode          # "ddc" | "kscreen" | None
        self.display = display    # номер дисплея ddcutil
        self.output = output      # имя выхода KWin / QScreen
        self.hw = hw
        self.dim = 0
        self.boost = 0


class Brightness(QObject):
    """Управление яркостью. Тяжёлые вызовы ddcutil — в отдельном потоке."""

    hwChanged = Signal()
    dimChanged = Signal()
    boostChanged = Signal()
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
        self._tray = False
        self._allow_close = False
        self._window = None
        self._autostart = os.path.exists(self._autostart_path())

        # очередь «последнее значение побеждает» по каждому монитору
        self._pending: dict[str, int] = {}
        self._lock = threading.Lock()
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

    def _queue(self, key: str, value: int) -> None:
        if not key:
            return
        with self._lock:
            self._pending[key] = value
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

    def _get_boost(self) -> int:
        monitor = self._current()
        return monitor.boost if monitor else 0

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
    boost = Property(int, _get_boost, notify=boostChanged)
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
        self._queue(monitor.key, value)

    @Slot(int)
    def setDim(self, value: int) -> None:
        value = max(0, min(MAX_DIM, int(value)))
        monitor = self._current()
        if monitor is None:
            return
        self._touched = True
        _log("setDim", value)
        if value > 0 and monitor.boost > 0:
            monitor.boost = 0
            self.boostChanged.emit()
        if value != monitor.dim:
            monitor.dim = value
            self.dimChanged.emit()

    @Slot(int)
    def setBoost(self, value: int) -> None:
        value = max(0, min(MAX_BOOST, int(value)))
        monitor = self._current()
        if monitor is None:
            return
        self._touched = True
        _log("setBoost", value)
        if value > 0 and monitor.dim > 0:
            monitor.dim = 0
            self.dimChanged.emit()
        if value != monitor.boost:
            monitor.boost = value
            self.boostChanged.emit()

    @Slot(int)
    def selectMonitor(self, index: int) -> None:
        if 0 <= index < len(self._monitors) and index != self._index:
            self._index = index
            _log("selectMonitor", index, self._monitors[index].title)
            self.monitorIndexChanged.emit()
            self.monitorChanged.emit()
            self.hwChanged.emit()
            self.dimChanged.emit()
            self.boostChanged.emit()

    @Slot()
    def reset(self) -> None:
        # сбрасываем все мониторы, а не только выбранный
        self._touched = True
        for monitor in self._monitors:
            monitor.dim = 0
            monitor.boost = 0
            monitor.hw = 100
            self._queue(monitor.key, 100)
        self.hwChanged.emit()
        self.dimChanged.emit()
        self.boostChanged.emit()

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
        while True:
            self._wake.wait()
            self._wake.clear()
            with self._lock:
                pending = self._pending
                self._pending = {}
            for key, value in pending.items():
                monitor = self._find(key)
                if monitor is None:
                    continue
                _log("apply", key, value)
                self._apply_hw(monitor, value)

    def _probe(self) -> list:
        """Находит мониторы: выходы KWin + сопоставление с DDC/CI."""
        kscreen = self._kscreen_outputs()
        ddc = self._ddc_displays() if self._ddc else {}
        items = []
        seen = set()
        for name, fallback in kscreen:
            if name in ddc:
                number, model = ddc[name]
                hw = self._read_ddc(number) if not self._touched else None
                items.append({
                    "key": name,
                    "title": f"{model} · {name}" if model else name,
                    "mode": "ddc",
                    "display": number,
                    "output": name,
                    "hw": hw if hw is not None else fallback,
                })
            else:
                items.append({
                    "key": name,
                    "title": name,
                    "mode": "kscreen",
                    "display": 0,
                    "output": name,
                    "hw": fallback,
                })
            seen.add(name)
        # DDC-мониторы, которых не оказалось среди выходов KWin
        for name, (number, model) in ddc.items():
            if name in seen:
                continue
            hw = self._read_ddc(number) if not self._touched else None
            items.append({
                "key": name,
                "title": model or name,
                "mode": "ddc",
                "display": number,
                "output": "",
                "hw": hw if hw is not None else 100,
            })
        return items

    def _kscreen_outputs(self) -> list:
        if not self._kscreen:
            return []
        try:
            data = json.loads(subprocess.run(
                [self._kscreen, "-j"], capture_output=True, text=True, timeout=10,
            ).stdout)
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
            result.append((name, max(0, min(100, value))))
        return result

    def _ddc_displays(self) -> dict:
        try:
            r = subprocess.run(
                [self._ddc, "--brief", "detect"],
                capture_output=True, text=True, timeout=25,
            )
        except Exception:
            return {}
        if r.returncode != 0:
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

    def _read_ddc(self, display: int):
        try:
            r = subprocess.run(
                [self._ddc, "--display", str(display), "--brief", "getvcp", "10"],
                capture_output=True, text=True, timeout=15,
            )
            m = re.search(r"VCP 10 C (\d+) (\d+)", r.stdout)
            if m:
                return int(m.group(1))
        except Exception:
            pass
        return None

    def _ddc_write(self, display: int, value: int) -> bool:
        """setvcp + контроль чтением; при сбое одна повторная попытка."""
        for _ in range(2):
            try:
                r = subprocess.run(
                    [self._ddc, "--display", str(display),
                     "--sleep-multiplier", "0.5", "setvcp", "10", str(value)],
                    capture_output=True, text=True, timeout=15,
                )
                if r.returncode != 0:
                    continue
                g = subprocess.run(
                    [self._ddc, "--display", str(display), "--brief", "getvcp", "10"],
                    capture_output=True, text=True, timeout=15,
                )
                m = re.search(r"VCP 10 C (\d+) (\d+)", g.stdout)
                if m and int(m.group(1)) == value:
                    return True
            except Exception:
                pass
        return False

    def _apply_hw(self, monitor: MonitorState, value: int) -> None:
        if monitor.mode == "ddc":
            if self._ddc_write(monitor.display, value):
                return
            # DDC не сработал — пробуем через KWin
            if self._kscreen and monitor.output:
                self._apply_kscreen(monitor.output, value)
            else:
                self._applyFailed.emit("ошибка записи DDC")
            return

        if monitor.mode == "kscreen":
            self._apply_kscreen(monitor.output, value)
        else:
            self._applyFailed.emit("монитор не найден")

    def _apply_kscreen(self, output: str, value: int) -> None:
        try:
            r = subprocess.run(
                [self._kscreen, f"output.{output}.brightness.{value}"],
                capture_output=True, text=True, timeout=10,
            )
            if r.returncode != 0:
                self._applyFailed.emit("ошибка KWin")
        except Exception:
            self._applyFailed.emit("ошибка KWin")

    def overlay_opacity(self, screen_name: str) -> tuple:
        """(затемнение, подсветка) экрана в долях 0..1."""
        monitor = None
        for item in self._monitors:
            if item.output == screen_name:
                monitor = item
                break
        if monitor is None and len(self._monitors) == 1:
            monitor = self._monitors[0]
        if monitor is None:
            return (0.0, 0.0)
        return (monitor.dim / 100.0, monitor.boost / 100.0)

    # ---------- слоты, вызываемые из фонового потока (через queued signal) ----------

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
            )
            for item in items
        ]

        placeholder = None
        if self._monitors and self._monitors[0].mode is None:
            placeholder = self._monitors[0]
        if placeholder is not None and self._touched:
            new[0].hw = placeholder.hw
            new[0].dim = placeholder.dim
            new[0].boost = placeholder.boost
            self._queue(new[0].key, new[0].hw)

        self._monitors = new
        self._index = 0
        self.monitorsChanged.emit()
        self.monitorIndexChanged.emit()
        self.monitorChanged.emit()
        self.hwChanged.emit()
        self.dimChanged.emit()
        self.boostChanged.emit()

        modes = {monitor.mode for monitor in new}
        if modes == {"ddc"}:
            text = "DDC/CI"
        elif "ddc" in modes:
            text = "DDC/CI + KWin"
        else:
            text = "KWin"
        if len(new) > 1:
            text += f" · {len(new)} мон."
        self._statusSet.emit(text)

    def _on_status(self, text: str) -> None:
        if text != self._status:
            self._status = text
            self.statusChanged.emit()

    def _on_apply_failed(self, text: str) -> None:
        self._on_status(text)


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
            dim, boost = backend.overlay_opacity(screen_name)
            item.setProperty("dimOpacity", dim)
            item.setProperty("boostOpacity", boost)
            item.setVisible(dim > 0 or boost > 0)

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
    backend.boostChanged.connect(update_overlays)
    backend.monitorsChanged.connect(update_overlays)
    app.screenAdded.connect(lambda _s: QTimer.singleShot(0, rebuild_overlays))
    app.screenRemoved.connect(lambda _s: QTimer.singleShot(0, rebuild_overlays))

    # ---------- окно ----------
    def show_window() -> None:
        window.show()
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
                + f"{backend.hw}% · затемнение {backend.dim}%"
                + f" · подсветка {backend.boost}%"
            )

        backend.hwChanged.connect(update_tray)
        backend.dimChanged.connect(update_tray)
        backend.boostChanged.connect(update_tray)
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
            elif name == "dim" and len(parts) > 1:
                backend.setDim(int(float(parts[1])))
            elif name == "boost" and len(parts) > 1:
                backend.setBoost(int(float(parts[1])))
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
        "set", "dim", "boost", "up", "down", "brighter", "darker", "reset",
        "monitor", "powerdevil", "kick", "hide", "quit", "autostart",
    )
    if not auto_hide:
        show_window()
    if command:
        execute(command)

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
