# Brightness+ (Яркость+)

**English** · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> Made for fun and vibe-coded with **DeepSeek V4.1 Flash**. Don't take it too seriously 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

[![KDE Store](https://img.shields.io/badge/KDE%20Store-Brightness--Plus-blue)](https://store.kde.org/p/2383546) [![OpenDesktop](https://img.shields.io/badge/OpenDesktop-Brightness--Plus-blue)](https://www.opendesktop.org/p/2383546)

A lightweight brightness utility for **KDE Plasma 6 / Wayland** with three modes:

* **monitor brightness** — 0–100 %: DDC/CI for external monitors, KWin or the backlight (`/sys/class/backlight`, `brightnessctl`) for laptops;
* **extra dimming** — a 0–90 % black overlay on top of all windows: you can go **below the hardware minimum**;
* **contrast** — 0–100 %: DDC/CI (VCP 12) for external monitors and a software ICC curve via KWin for laptops and screens without DDC/CI.

Settings are per monitor: pick one in the list in the window.

The overlay is drawn via `zwlr_layer_shell_v1` (`LayerOverlay`), is fully transparent to mouse and keyboard, and works above regular and fullscreen windows. KDE draws it without capturing input, so clicks pass through.

![Screenshot](docs/screenshot.png)

| Light theme | Dark theme |
| --- | --- |
| ![Light theme](docs/screenshot-light.png) | ![Dark theme](docs/screenshot-dark.png) |

![Extra dimming: 0% vs 45%](docs/dimming-demo.png)

## Features

* Sliders for monitor brightness, contrast, and dimming, a «Reset» button, and an active-backend indicator (DDC/CI, KWin, or Backlight).
* Multiple monitors: each one has its own brightness, contrast, and dimming; choose a monitor in the window.
* A «Restart PowerDevil» button — for when brightness gets stuck or KDE resets it.
* System tray icon: «Open», «Reset», «Quit», with the current values in the title.
* Closing the window hides it to the tray; the app keeps running.
* Single instance: launching it again sends the command to the running process.
* «Start automatically at login» checkbox — the app starts minimized to the tray. The window has a fixed size and cannot be maximized.
* CLI commands — handy for global keyboard shortcuts.
* No root, no KDE patches, no background compositor effects. Idle CPU usage: 0 %.

## Requirements

* KDE Plasma 6, **Wayland** session (the overlay does not work on X11);
* `ddcutil` — external monitors over DDC/CI (optional: without it, KWin and the backlight are used);
* `brightnessctl` — optional, for the laptop backlight;
* `PySide6` (Qt 6 Quick);
* QML modules: `kirigami`, `layer-shell-qt`, `qqc2-desktop-style`;
* for the tray icon: `libayatana-appindicator`, `python-gobject`, `gtk3` (without them the app still works, just without a tray icon).

Arch Linux:

```bash
sudo pacman -S --needed ddcutil pyside6 kirigami layer-shell-qt \
    qqc2-desktop-style libayatana-appindicator python-gobject gtk3
```

Debian / Ubuntu (for source installs; the `.deb` pulls dependencies automatically):

```bash
sudo apt install ddcutil brightnessctl python3-pyside6.qml \
    qml6-module-org-kde-kirigami qml6-module-org-kde-layershell \
    qml6-module-qtquick-controls qml6-module-qtquick-layouts \
    libayatana-appindicator3-1 python3-gi gir1.2-ayatanaappindicator3-0.1
```

Fedora (the `.rpm` pulls dependencies automatically):

```bash
sudo dnf install ddcutil brightnessctl python3-pyside6 kf6-kirigami \
    layer-shell-qt qqc2-desktop-style libayatana-appindicator-gtk3 \
    python3-gobject gtk3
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

* `Brightness_1.1.0_all.deb` — Debian/Ubuntu: `sudo apt install ./Brightness_1.1.0_all.deb`
* `Brightness-1.1.0-1.noarch.rpm` — Fedora/openSUSE: `sudo dnf install ./Brightness-1.1.0-1.noarch.rpm`
* `brightness-plus-1.1.0-1-any.pkg.tar.zst` — Arch Linux: `sudo pacman -U ./brightness-plus-1.1.0-1-any.pkg.tar.zst`
* `Brightness-1.1.0.tar.gz` — portable archive: `tar -xzf Brightness-1.1.0.tar.gz && cd brightness-plus-1.1.0 && ./install.sh`

Checksums are in `SHA256SUMS`.

## Usage

Open «Яркость+» from the application menu or run:

```bash
brightness-plus
```

* **Monitor** — choose a monitor in the list; each one keeps its own brightness, contrast, and dimming.
* **Monitor brightness** — DDC/CI for an external monitor, KWin or backlight for a laptop.
* **Contrast** — DDC/CI (VCP 12) for an external monitor, a software ICC curve for a laptop. On startup the current monitor contrast is read and remembered as the default.
* **Extra dimming** — a black overlay; darker than KDE's built-in slider can go. It does not conflict with contrast.
* **Reset** — all monitors: brightness 100 %, dimming 0 %, contrast back to the value read at startup.
* **Restart PowerDevil** — `systemctl --user restart plasma-powerdevil.service`.

Dimming values are not saved between runs — after you quit, the screen returns to normal. External-monitor contrast lives in the monitor itself; the ICC profile is removed on exit.

### Keyboard shortcuts

«System Settings → Shortcuts → Command»:

```bash
brightness-plus up 10      # brighter by 10 %
brightness-plus down 10    # darker by 10 %
brightness-plus set 70     # monitor brightness 70 %
brightness-plus dim 40     # dimming 40 %
brightness-plus contrast 70 # contrast 70 %
brightness-plus monitor 2  # select monitor (1..N)
brightness-plus reset      # everything back to defaults
brightness-plus powerdevil # restart PowerDevil
brightness-plus show       # open the window
brightness-plus quit       # quit
```

## How it works

* **Brightness** is written with `ddcutil --display N setvcp 10 V` and verified by reading `getvcp 10`; when the bus is busy it retries up to three times. If an output is not in `ddcutil` (a laptop, a screen without DDC/CI), I2C is not touched: `kscreenctl`/`kscreen-doctor` is used instead, then `/sys/class/backlight` or `brightnessctl`.
* **Contrast** is written to VCP 12 on DDC/CI monitors and verified by reading. For laptops and screens without DDC/CI, a temporary ICC profile with a contrast curve is created and applied via `kscreenctl … set-icc-profile` (the equivalent of `kscreen-doctor output.<NAME>.iccProfilePath`); the original profile is restored on exit.
* **Monitors** are matched like this: KWin outputs (`kscreenctl list-outputs --json`) are linked to DDC displays by DRM connector (`card1-HDMI-A-1` → `HDMI-A-1`). Each monitor has its own DDC number and its own dimming overlay.
* **Debounce and locking** — the slider has a 180 ms debounce, all `ddcutil` calls share one lock and are retried when the bus is busy (conflict with PowerDevil).
* **Dimming** — a fullscreen Wayland window with `zwlr_layer_shell_v1` on the `overlay` layer. `Qt.WindowTransparentForInput` is enabled and the input region is left empty, so the layer does not intercept clicks. For translucency, `QQuickWindow.setDefaultAlphaBuffer(True)` is called before any window is created.
* **Tray** — a StatusNotifierItem via `libayatana-appindicator`: Qt's built-in `QSystemTrayIcon` does not register on Wayland in Plasma.

## Limitations

* Wayland and KDE Plasma 6 only (uses `org.kde.layershell`).
* DDC/CI quality and availability depend on the monitor, cable, and port.
* Software contrast on a laptop is an ICC curve: it only works while KWin applies the colour profile and does not change the panel's physical backlight. On HDR screens the behaviour may differ.
* Multi-monitor mode was tested on a single screen only: the second monitor died, so running two displays at once could not be verified. The code supports multiple monitors, but this was not tested. Помянем.

## Uninstallation

```bash
# from the repository folder — or, if it is gone:
./uninstall.sh
~/.local/share/brightness-plus/uninstall.sh

# packages:
sudo apt remove brightness-plus    # Debian / Ubuntu
sudo dnf remove brightness-plus    # Fedora
sudo pacman -R brightness-plus     # Arch Linux
```

## License

MIT — see [LICENSE](LICENSE).
