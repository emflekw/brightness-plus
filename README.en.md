# Brightness+ (Яркость+)

**English** · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.md) · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> Made for fun and vibe-coded with **DeepSeek V4.1 Flash**. Don't take it too seriously 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

A lightweight brightness utility for **KDE Plasma 6 / Wayland** with three modes:

* **monitor brightness** — directly via DDC/CI, 0–100 % (the same range as KDE's built-in slider, but with write verification);
* **extra dimming** — a 0–90 % black overlay on top of all windows: you can go **below the hardware minimum**;
* **extra boost** — a 0–50 % white overlay: you can go **above the hardware maximum** (at the cost of slightly lower contrast).

Settings are per monitor: pick one in the list in the window.

The overlay is drawn via `zwlr_layer_shell_v1` (`LayerOverlay`), is fully transparent to mouse and keyboard, and works above regular and fullscreen windows. KDE draws it without capturing input, so clicks pass through.

![Screenshot](docs/screenshot.png)

## Features

* Sliders for monitor brightness, dimming, and boost, a «Reset» button, and DDC/CI status.
* Multiple monitors: each one has its own brightness, dimming, and boost; choose a monitor in the window.
* A «Restart PowerDevil» button — for when brightness gets stuck or KDE resets it.
* System tray icon: «Open», «Reset», «Quit», with the current values in the title.
* Closing the window hides it to the tray; the app keeps running.
* Single instance: launching it again sends the command to the running process.
* «Start automatically at login» checkbox — the app starts minimized to the tray. The window has a fixed size and cannot be maximized.
* CLI commands — handy for global keyboard shortcuts.
* No root, no KDE patches, no background compositor effects. Idle CPU usage: 0 %.

## Requirements

* KDE Plasma 6, **Wayland** session (the overlay does not work on X11);
* `ddcutil` — monitor brightness access;
* `PySide6` (Qt 6 Quick);
* QML modules: `kirigami`, `layer-shell-qt`, `qqc2-desktop-style`;
* for the tray icon: `libayatana-appindicator`, `python-gobject`, `gtk3` (without them the app still works, just without a tray icon).

Arch Linux:

```bash
sudo pacman -S --needed ddcutil pyside6 kirigami layer-shell-qt \
    qqc2-desktop-style libayatana-appindicator python-gobject gtk3
```

Make sure the monitor responds over DDC/CI:

```bash
ddcutil detect
ddcutil getvcp 10
```

## Installation

```bash
git clone https://github.com/emflekw/brightness-plus.git
cd brightness-plus
./install.sh
```

The script copies the files to `~/.local/share/brightness-plus`, creates the
`~/.local/bin/brightness-plus` command, and adds a «Яркость+» entry to the
application menu. Make sure `~/.local/bin` is in your `PATH`.

## Ready-made packages

Prebuilt packages are available in [releases](https://github.com/emflekw/brightness-plus/releases):

* `Brightness_1.0.0_all.deb` — Debian/Ubuntu: `sudo apt install ./Brightness_1.0.0_all.deb`
* `Brightness-1.0.0-1.noarch.rpm` — Fedora/openSUSE: `sudo dnf install ./Brightness-1.0.0-1.noarch.rpm`
* `brightness-plus-1.0.0-1-any.pkg.tar.zst` — Arch Linux: `sudo pacman -U ./brightness-plus-1.0.0-1-any.pkg.tar.zst`
* `Brightness-1.0.0.tar.gz` — portable archive: `tar -xzf Brightness-1.0.0.tar.gz && cd brightness-plus-1.0.0 && ./install.sh`

Checksums are in `SHA256SUMS`.

## Usage

Open «Яркость+» from the application menu or run:

```bash
brightness-plus
```

* **Monitor** — choose a monitor in the list; each one keeps its own brightness, dimming, and boost.
* **Monitor brightness** — hardware brightness via DDC/CI.
* **Extra dimming** — a black overlay; darker than KDE's built-in slider can go.
* **Extra boost** — a white overlay; brighter than the hardware maximum. Dimming and boost are mutually exclusive.
* **Reset** — all monitors: 100 %, dimming and boost 0 %.
* **Restart PowerDevil** — `systemctl --user restart plasma-powerdevil.service`.

Dimming/boost values are not saved between runs — after you quit, the screen returns to normal.

### Keyboard shortcuts

«System Settings → Shortcuts → Command»:

```bash
brightness-plus up 10      # brighter by 10 %
brightness-plus down 10    # darker by 10 %
brightness-plus set 70     # monitor brightness 70 %
brightness-plus dim 40     # dimming 40 %
brightness-plus boost 25   # boost 25 %
brightness-plus monitor 2  # select monitor (1..N)
brightness-plus reset      # everything back to defaults
brightness-plus powerdevil # restart PowerDevil
brightness-plus show       # open the window
brightness-plus quit       # quit
```

## How it works

* **Monitor brightness** is written with `ddcutil --display N setvcp 10 V` and verified by reading `getvcp 10`; on failure it retries, then falls back to `kscreen-doctor`.
* **Monitors** are matched like this: KWin outputs (`kscreen-doctor -j`) are linked to DDC displays by DRM connector (`card1-HDMI-A-1` → `HDMI-A-1`). Each monitor has its own DDC number and its own dimming overlay.
* **Dimming/boost** — a fullscreen Wayland window with `zwlr_layer_shell_v1` on the `overlay` layer. `Qt.WindowTransparentForInput` is enabled and the input region is left empty, so the layer does not intercept clicks. For translucency, `QQuickWindow.setDefaultAlphaBuffer(True)` is called before any window is created.
* **Tray** — a StatusNotifierItem via `libayatana-appindicator`: Qt's built-in `QSystemTrayIcon` does not register on Wayland in Plasma.

## Limitations

* Wayland and KDE Plasma 6 only (uses `org.kde.layershell`).
* DDC/CI quality and availability depend on the monitor, cable, and port.
* The software boost raises the black level, so contrast drops slightly — a physical limitation of this approach.
* Multi-monitor mode was tested on a single screen only: the second monitor died, so running two displays at once could not be verified. The code supports multiple monitors, but this was not tested. Помянем.

## Uninstallation

```bash
./uninstall.sh
```

## License

MIT — see [LICENSE](LICENSE).
