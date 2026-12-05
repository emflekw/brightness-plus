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
HERE = os.path.dirname(os.path.abspath(__file__))
QML_DIR = "/usr/lib/qt6/qml"  # системные QML-модули (Kirigami, layer-shell)

MAX_DIM = 90  # % черного в программном затемнении
MAX_BOOST = 50  # % белого в программной подсветке

_DEBUG = bool(os.environ.get("BRIGHTNESS_PLUS_DEBUG"))


def _log(*args) -> None:
    if _DEBUG:
        print("[brightness+]", *args, flush=True)


class Brightness(QObject):
    """Управление яркостью. Тяжёлые вызовы ddcutil — в отдельном потоке."""

    hwChanged = Signal()
    dimChanged = Signal()
    boostChanged = Signal()
    statusChanged = Signal()
    monitorChanged = Signal()
    trayAvailableChanged = Signal()
    allowCloseChanged = Signal()

    _hwDetected = Signal(int)
    _monitorDetected = Signal(str)
    _statusSet = Signal(str)
    _applyFailed = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self._hw = 100
        self._dim = 0
        self._boost = 0
        self._status = "поиск монитора…"
        self._monitor = ""
        self._mode = None          # "ddc" | "kscreen"
        self._output = ""
        self._ddc = shutil.which("ddcutil")
        self._kscreen = shutil.which("kscreen-doctor")
        self._tray = False
        self._allow_close = False
        self._window = None

        # очередь «последнее значение побеждает»
        self._pending = None
        self._lock = threading.Lock()
        self._wake = threading.Event()
        self._touched = False

        self._hwDetected.connect(self._on_hw_detected)
        self._monitorDetected.connect(self._on_monitor_detected)
        self._statusSet.connect(self._on_status)
        self._applyFailed.connect(self._on_apply_failed)

        threading.Thread(target=self._worker, daemon=True).start()

    # ---------- свойства для QML ----------

    def _get_hw(self) -> int:
        return self._hw

    def _get_dim(self) -> int:
        return self._dim

    def _get_boost(self) -> int:
        return self._boost

    def _get_status(self) -> str:
        return self._status

    def _get_monitor(self) -> str:
        return self._monitor

    def _get_tray(self) -> bool:
        return self._tray

    def _get_allow_close(self) -> bool:
        return self._allow_close

    hw = Property(int, _get_hw, notify=hwChanged)
    dim = Property(int, _get_dim, notify=dimChanged)
    boost = Property(int, _get_boost, notify=boostChanged)
    status = Property(str, _get_status, notify=statusChanged)
    monitor = Property(str, _get_monitor, notify=monitorChanged)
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
        self._touched = True
        if value != self._hw:
            self._hw = value
            self.hwChanged.emit()
        with self._lock:
            self._pending = value
        self._wake.set()

    @Slot(int)
    def setDim(self, value: int) -> None:
        value = max(0, min(MAX_DIM, int(value)))
        _log("setDim", value)
        if value > 0 and self._boost > 0:
            self._boost = 0
            self.boostChanged.emit()
        if value != self._dim:
            self._dim = value
            self.dimChanged.emit()

    @Slot(int)
    def setBoost(self, value: int) -> None:
        value = max(0, min(MAX_BOOST, int(value)))
        _log("setBoost", value)
        if value > 0 and self._dim > 0:
            self._dim = 0
            self.dimChanged.emit()
        if value != self._boost:
            self._boost = value
            self.boostChanged.emit()

    @Slot()
    def reset(self) -> None:
        self.setDim(0)
        self.setBoost(0)
        self.setHw(100)

    # ---------- фоновая часть ----------

    def _worker(self) -> None:
        _log("worker start")
        try:
            self._detect()
        except Exception:
            self._statusSet.emit("нет доступа к монитору")
        while True:
            self._wake.wait()
            self._wake.clear()
            with self._lock:
                value = self._pending
                self._pending = None
            if value is not None:
                _log("apply", value)
                self._apply_hw(value)

    def _detect(self) -> None:
        if self._ddc:
            try:
                r = subprocess.run(
                    [self._ddc, "--brief", "detect"],
                    capture_output=True, text=True, timeout=20,
                )
                if r.returncode == 0 and "Display 1" in r.stdout:
                    model = re.search(r"Monitor:\s*(.+)", r.stdout)
                    conn = re.search(r"DRM connector:\s*(\S+)", r.stdout)
                    parts = []
                    if model:
                        parts.append(model.group(1).strip().rstrip(":"))
                    if conn:
                        parts.append(conn.group(1))
                    self._mode = "ddc"
                    self._monitorDetected.emit(" · ".join(parts) or "DDC/CI")
                    self._statusSet.emit("DDC/CI")

                    g = subprocess.run(
                        [self._ddc, "--brief", "getvcp", "10"],
                        capture_output=True, text=True, timeout=15,
                    )
                    m = re.search(r"VCP 10 C (\d+) (\d+)", g.stdout)
                    if m and not self._touched:
                        self._hwDetected.emit(int(m.group(1)))
                    return
            except Exception:
                pass

        # запасной путь: яркость через KWin
        if self._kscreen and self._detect_kscreen():
            try:
                data = json.loads(subprocess.run(
                    [self._kscreen, "-j"], capture_output=True, text=True, timeout=10,
                ).stdout)
                for out in data.get("outputs", []):
                    if out.get("enabled") and out.get("connected") and out.get("name") == self._output:
                        if not self._touched:
                            self._hwDetected.emit(round(float(out.get("brightness", 1.0)) * 100))
                        break
            except Exception:
                pass
            return

        self._statusSet.emit("монитор недоступен")

    def _detect_kscreen(self) -> bool:
        try:
            data = json.loads(subprocess.run(
                [self._kscreen, "-j"], capture_output=True, text=True, timeout=10,
            ).stdout)
            for out in data.get("outputs", []):
                if out.get("enabled") and out.get("connected"):
                    self._output = out.get("name", "")
                    self._mode = "kscreen"
                    self._monitorDetected.emit(self._output)
                    self._statusSet.emit("KWin")
                    return True
        except Exception:
            pass
        return False

    def _ddc_write(self, value: int) -> bool:
        """setvcp + контроль чтением; при сбое одна повторная попытка."""
        for _ in range(2):
            try:
                r = subprocess.run(
                    [self._ddc, "--sleep-multiplier", "0.5", "setvcp", "10", str(value)],
                    capture_output=True, text=True, timeout=15,
                )
                if r.returncode != 0:
                    continue
                g = subprocess.run(
                    [self._ddc, "--brief", "getvcp", "10"],
                    capture_output=True, text=True, timeout=15,
                )
                m = re.search(r"VCP 10 C (\d+) (\d+)", g.stdout)
                if m and int(m.group(1)) == value:
                    return True
            except Exception:
                pass
        return False

    def _apply_hw(self, value: int) -> None:
        if self._mode == "ddc":
            if self._ddc_write(value):
                return
            # DDC не сработал — пробуем через KWin
            if self._kscreen and (self._mode != "kscreen") and self._detect_kscreen():
                self._apply_kscreen(value)
            else:
                self._applyFailed.emit("ошибка записи DDC")
            return

        if self._mode == "kscreen":
            self._apply_kscreen(value)
        else:
            self._applyFailed.emit("монитор не найден")

    def _apply_kscreen(self, value: int) -> None:
        try:
            r = subprocess.run(
                [self._kscreen, f"output.{self._output}.brightness.{value}"],
                capture_output=True, text=True, timeout=10,
            )
            if r.returncode != 0:
                self._applyFailed.emit("ошибка KWin")
        except Exception:
            self._applyFailed.emit("ошибка KWin")

    # ---------- слоты, вызываемые из фонового потока (через queued signal) ----------

    def _on_hw_detected(self, value: int) -> None:
        _log("detected hw", value, "touched", self._touched)
        if self._touched:
            return
        value = max(0, min(100, value))
        if value != self._hw:
            self._hw = value
            self.hwChanged.emit()

    def _on_monitor_detected(self, name: str) -> None:
        if name != self._monitor:
            self._monitor = name
            self.monitorChanged.emit()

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
            "brightness-high",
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
    icon = QIcon.fromTheme("brightness-high")
    if not icon.isNull():
        window.setIcon(icon)

    # ---------- программное затемнение: по одному слою на экран ----------
    overlay_component = QQmlComponent(engine, os.path.join(HERE, "Overlay.qml"))
    overlays = []

    def rebuild_overlays() -> None:
        for old in overlays:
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
            item.setProperty("dimOpacity", backend.dim / 100.0)
            item.setProperty("boostOpacity", backend.boost / 100.0)
            item.setVisible(backend.dim > 0 or backend.boost > 0)
            overlays.append(item)

    def update_overlays() -> None:
        opacity = backend.dim / 100.0
        boost = backend.boost / 100.0
        visible = backend.dim > 0 or backend.boost > 0
        for item in overlays:
            item.setProperty("dimOpacity", opacity)
            item.setProperty("boostOpacity", boost)
            item.setVisible(visible)

    rebuild_overlays()
    backend.dimChanged.connect(update_overlays)
    backend.boostChanged.connect(update_overlays)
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
            tray.set_text(
                f"Яркость+ · монитор {backend.hw}% · затемнение {backend.dim}%"
                f" · подсветка {backend.boost}%"
            )

        backend.hwChanged.connect(update_tray)
        backend.dimChanged.connect(update_tray)
        backend.boostChanged.connect(update_tray)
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
        "hide", "quit",
    )
    if not auto_hide:
        show_window()
    if command:
        execute(command)

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
