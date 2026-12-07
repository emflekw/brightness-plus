# Brightness+ (Яркость+)

**English** · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> Made for fun and vibe-coded with **DeepSeek V4.1 Flash**. Don't take it too seriously 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

[![KDE Store](https://img.shields.io/badge/KDE%20Store-Brightness--Plus-blue)](https://store.kde.org/p/2383546) [![OpenDesktop](https://img.shields.io/badge/OpenDesktop-Brightness--Plus-blue)](https://www.opendesktop.org/p/2383546)

A lightweight brightness utility for **KDE Plasma 6 and GNOME / Wayland** with three modes:

* **monitor brightness** — 0–100 %: DDC/CI for external monitors, KWin or GNOME for laptops, and the backlight (`/sys/class/backlight`, `brightnessctl`) as a fallback;
* **extra dimming** — 0–90 % below the hardware minimum: a layer-shell black overlay on KDE, or a gamma-LUT (VCGT) curve via colord on GNOME;
* **contrast** — 0–100 %: DDC/CI (VCP 12) for external monitors and a software ICC curve via KWin (KDE) or colord (GNOME) for laptops and screens without DDC/CI. **On some monitors (for example LG) software contrast may cause artifacts; 100 % is the safe value.**

Settings are per monitor: pick one in the list in the window.

On KDE the dimming layer is drawn via `zwlr_layer_shell_v1` (`LayerOverlay`), fully transparent to mouse and keyboard, and works above regular and fullscreen windows. On GNOME/Mutter there is no layer-shell, so dimming and contrast are applied through the monitor gamma LUT via a temporary colord ICC profile (VCGT). Clicks are never intercepted on either desktop.

![Screenshot](docs/screenshot.png)

| Light theme | Dark theme |
| --- | --- |
| ![Light theme](docs/screenshot-light.png) | ![Dark theme](docs/screenshot-dark.png) |

![GNOME mode](docs/screenshot-gnome.png)

![Extra dimming: 0% vs 45%](docs/dimming-demo.png)

## Features

* Sliders for monitor brightness, contrast, and dimming, a «Reset» button, and an active-backend indicator (DDC/CI, KWin, GNOME, or Backlight).
* A **Settings** tab: Auto / KDE Plasma / GNOME desktop mode and the interface language (English, Russian, Ukrainian, German, French, Spanish, Portuguese, Chinese, Japanese, Korean, and the joke «rofl» locale).
* A visible warning that software contrast may cause artifacts on some monitors; 100 % is always safe.
* Multiple monitors: each one has its own brightness, contrast, and dimming; choose a monitor in the window.
* A «Restart PowerDevil» button on KDE — for when brightness gets stuck or KDE resets it. On GNOME there is a «Refresh monitor list» button instead.
* System tray icon: «Open», «Reset», «Quit», with the current values in the title (on GNOME it needs the AppIndicator extension).
* Closing the window hides it to the tray; the app keeps running.
* Single instance: launching it again sends the command to the running process.
* «Start automatically at login» checkbox — the app starts minimized to the tray. The window has a fixed size and cannot be maximized.
* CLI commands — handy for global keyboard shortcuts.
* No root, no KDE patches, no background compositor effects. Idle CPU usage: 0 %.

## Requirements

* KDE Plasma 6 or GNOME on a **Wayland** session (dimming uses layer-shell on KDE and the colord gamma LUT on GNOME; X11 is not supported);
* `ddcutil` — external monitors over DDC/CI. On GNOME this is effectively **required** for external-monitor brightness; on KDE it is optional (KWin can fall back);
* `brightnessctl` — optional, for the laptop backlight;
* `PySide6` (Qt 6 Quick);
* `colord` — ICC contrast and gamma-LUT dimming on GNOME;
* `layer-shell-qt` — KDE overlay above panels (optional; without it a fullscreen window is used);
* for the tray icon: `libayatana-appindicator`, `python-gobject`, `gtk3` (without them the app still works, just without a tray icon).

Arch Linux / CachyOS:

```bash
sudo pacman -S --needed ddcutil pyside6 colord \
    libayatana-appindicator python-gobject gtk3
# optional on KDE:
sudo pacman -S --needed layer-shell-qt
```

Debian / Ubuntu (for source installs; the `.deb` pulls dependencies automatically):

```bash
sudo apt install ddcutil brightnessctl python3-pyside6.qml colord \
    qml6-module-qtquick-controls qml6-module-qtquick-layouts \
    libayatana-appindicator3-1 python3-gi gir1.2-ayatanaappindicator3-0.1
# optional on KDE:
sudo apt install qml6-module-org-kde-layershell
```

Fedora (the `.rpm` pulls dependencies automatically):

```bash
sudo dnf install ddcutil brightnessctl python3-pyside6 colord \
    libayatana-appindicator-gtk3 python3-gobject gtk3
# optional on KDE:
sudo dnf install layer-shell-qt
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

* `Brightness_1.2.2_all.deb` — Debian/Ubuntu: `sudo apt install ./Brightness_1.2.2_all.deb`
* `Brightness-1.2.2-1.noarch.rpm` — Fedora/openSUSE: `sudo dnf install ./Brightness-1.2.2-1.noarch.rpm`
* `brightness-plus-1.2.2-1-any.pkg.tar.zst` — Arch Linux: `sudo pacman -U ./brightness-plus-1.2.2-1-any.pkg.tar.zst`
* `Brightness-1.2.2.tar.gz` — portable archive: `tar -xzf Brightness-1.2.2.tar.gz && cd brightness-plus-1.2.2 && ./install.sh`

Checksums are in `SHA256SUMS`.

## Usage

Open «Яркость+» from the application menu or run:

```bash
brightness-plus
```

* **Monitor** — choose a monitor in the list; each one keeps its own brightness, contrast, and dimming.
* **Monitor brightness** — DDC/CI for an external monitor, KWin/GNOME or backlight for a laptop.
* **Contrast** — DDC/CI (VCP 12) for an external monitor, a software ICC curve for a laptop (KWin on KDE, colord on GNOME). On startup the current monitor contrast is read and remembered as the default. On some monitors (e.g. LG) software contrast may cause artifacts — keep it at 100 % there.
* **Extra dimming** — a layer-shell overlay on KDE or a gamma-LUT (VCGT) curve via colord on GNOME; darker than the desktop's built-in slider can go. It does not conflict with contrast.
* **Reset** — all monitors: brightness 100 %, dimming 0 %, contrast back to the value read at startup.
* **Settings** — choose Auto / KDE Plasma / GNOME and the interface language. Changing the desktop mode restarts the app; the language switches instantly.
* **Restart PowerDevil** — KDE only: `systemctl --user restart plasma-powerdevil.service`.
* **Refresh monitor list** — GNOME only: re-reads the connected displays after a cable change.

Dimming values are not saved between runs — after you quit, the screen returns to normal. External-monitor contrast lives in the monitor itself; the ICC profile is removed on exit.

### Keyboard shortcuts

«System Settings → Shortcuts → Command» (KDE) or «Settings → Keyboard → Custom Shortcuts» (GNOME):

```bash
brightness-plus up 10      # brighter by 10 %
brightness-plus down 10    # darker by 10 %
brightness-plus set 70     # monitor brightness 70 %
brightness-plus dim 40     # dimming 40 %
brightness-plus contrast 70 # contrast 70 %
brightness-plus monitor 2  # select monitor (1..N)
brightness-plus refresh    # re-read the monitor list
brightness-plus lang de    # interface language (en, ru, de, …)
brightness-plus desktop gnome # desktop mode: auto|kde|gnome
brightness-plus reset      # everything back to defaults
brightness-plus powerdevil # restart PowerDevil (KDE)
brightness-plus show       # open the window
brightness-plus quit       # quit
```

## How it works

* **Brightness** is written with `ddcutil --display N setvcp 10 V` and verified by reading `getvcp 10`; when the bus is busy it retries up to three times. If an output is not in `ddcutil` (a laptop, a screen without DDC/CI), I2C is not touched: on KDE `kscreenctl`/`kscreen-doctor` is used, on GNOME `org.gnome.SettingsDaemon.Power.Screen`, then `/sys/class/backlight` or `brightnessctl`.
* **Contrast** is written to VCP 12 on DDC/CI monitors and verified by reading. For laptops and screens without DDC/CI, a temporary ICC profile with a contrast curve is created and applied via `kscreenctl … set-icc-profile` on KDE or `colormgr` on GNOME; the original profile is restored on exit. On GNOME Mutter applies only the profile's **VCGT** tag, so contrast and dimming are combined into that tag.
* **Monitors** are matched like this: KWin outputs (`kscreenctl list-outputs --json`) or Qt screens on GNOME are linked to DDC displays by DRM connector (`card1-HDMI-A-1` → `HDMI-1`). Each monitor has its own DDC number and its own dimming state.
* **Debounce and locking** — the slider has a 180 ms debounce, all `ddcutil` calls share one lock and are retried when the bus is busy (conflict with PowerDevil).
* **Dimming** — on KDE, a fullscreen Wayland window with `zwlr_layer_shell_v1` on the `overlay` layer. On GNOME/Mutter, a temporary colord ICC profile whose VCGT curve scales the gamma LUT; the original profile is restored on exit and repaired on startup after a crash. For translucency, `QQuickWindow.setDefaultAlphaBuffer(True)` is called before any window is created.
* **Tray** — a StatusNotifierItem via `libayatana-appindicator`: Qt's built-in `QSystemTrayIcon` does not register on Wayland. GNOME needs the AppIndicator extension for the icon to appear.

## Limitations

* Wayland only: KDE Plasma 6 or GNOME. X11 is not supported.
* On GNOME, external-monitor brightness requires `ddcutil` — Mutter has no built-in external-brightness API. Without `ddcutil` the dimming slider still works.
* DDC/CI quality and availability depend on the monitor, cable, and port. Some monitors accept brightness but ignore contrast writes (VCP 12); then the app falls back to the ICC curve.
* **Software contrast may cause artifacts on some monitors.** On LG and similar panels reducing contrast through the ICC/VCGT curve can produce banding or a washed-out image; 100 % is the safe value there. This is a monitor limitation, not a bug in the app.
* Software contrast on a laptop is an ICC curve: it only works while the desktop applies the colour profile and does not change the panel's physical backlight. On HDR screens the behaviour may differ.
* Tested on Arch Linux / CachyOS with KDE Plasma 6 and GNOME Wayland, including two monitors. Other distributions are built from the same sources but are not tested by the author — one person with AI cannot physically test every distribution.

## Tested on

* Arch Linux / CachyOS, KDE Plasma 6 Wayland;
* Arch Linux / CachyOS, GNOME Wayland (two monitors, DDC/CI brightness, colord gamma-LUT dimming, colord contrast).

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
