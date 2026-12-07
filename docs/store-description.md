# Brightness-Plus — store description

## English

**Brightness-Plus** is a lightweight brightness, contrast and extra-dimming utility for **KDE Plasma 6 and GNOME on Wayland**.

### Features

- **Monitor brightness 0–100 %** — DDC/CI for external monitors, KWin or GNOME for laptops, and `/sys/class/backlight` / `brightnessctl` as a fallback.
- **Extra dimming 0–90 %** — go below the monitor's hardware minimum. On KDE it is a click-through layer-shell overlay; on GNOME it uses the monitor gamma LUT through a temporary colord ICC profile.
- **Contrast 0–100 %** — DDC/CI (VCP 12) for external monitors, a software ICC/VCGT curve for laptops and screens without DDC/CI.
- **Per-monitor settings** — each display keeps its own brightness, contrast and dimming.
- **Settings tab** — choose **Auto / KDE Plasma / GNOME** and switch the interface language: English, Russian, Ukrainian, German, French, Spanish, Portuguese (Brazil), Simplified Chinese, Traditional Chinese, Japanese, Korean and the joke «rofl» locale.
- **Native-feeling GNOME mode** — a compact Adwaita-style window with its own layout; KDE keeps its usual look.
- **Tray icon, autostart, single instance and CLI commands** for global keyboard shortcuts.

### Important note about contrast

On some monitors — notably **LG** — software contrast can cause banding, a washed-out image or other artifacts. **100 % is the safe value** on such panels; use brightness and extra dimming instead. This is a monitor limitation, not a bug in the app. DDC/CI contrast works on monitors that implement VCP 12 correctly.

### Requirements

- KDE Plasma 6 or GNOME, **Wayland** session;
- `ddcutil` for external-monitor brightness/contrast;
- `colord` for GNOME dimming and contrast;
- `PySide6` (Qt 6 Quick);
- optional: `brightnessctl`, `layer-shell-qt` (KDE overlay), `libayatana-appindicator` + `python-gobject` + `gtk3` (tray).

### Packages

- Debian/Ubuntu: `Brightness_1.2.3_all.deb`
- Fedora/openSUSE: `Brightness-1.2.3-1.noarch.rpm`
- Arch Linux: `brightness-plus-1.2.3-1-any.pkg.tar.zst`
- Portable: `Brightness-1.2.3.tar.gz`

Download from [GitHub releases](https://github.com/emflekw/brightness-plus/releases).

### Links

- Source code and documentation: https://github.com/emflekw/brightness-plus
- KDE Store: https://store.kde.org/p/2383546
- OpenDesktop: https://www.opendesktop.org/p/2383546

---

## Русский (кратко)

**Brightness-Plus** — лёгкая утилита яркости, контрастности и дополнительного затемнения для **KDE Plasma 6 и GNOME / Wayland**.

- Яркость монитора 0–100 % через DDC/CI, KWin/GNOME или подсветку.
- Доп. затемнение 0–90 % ниже аппаратного минимума: слой layer-shell в KDE, гамма-кривая через colord в GNOME.
- Контраст 0–100 %: DDC/CI (VCP 12) или программная ICC/VCGT-кривая.
- Вкладка «Настройки»: режим «Авто / KDE Plasma / GNOME» и 12 языков интерфейса, включая шуточный «рофлянский».
- **Режим GNOME** — компактное окно в стиле Adwaita; в KDE остаётся привычный вид.
- **Важно:** на некоторых мониторах (например, LG) программная контрастность может давать артефакты — безопасное значение **100 %**. Это ограничение монитора, а не ошибка приложения.
