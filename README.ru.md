# Яркость+ (Brightness+)

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · **Русский** · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> Сделано по приколу и навайбкожено с **DeepSeek V4.1 Flash**. Не воспринимайте слишком серьёзно 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

[![KDE Store](https://img.shields.io/badge/KDE%20Store-Brightness--Plus-blue)](https://store.kde.org/p/2383546) [![OpenDesktop](https://img.shields.io/badge/OpenDesktop-Brightness--Plus-blue)](https://www.opendesktop.org/p/2383546)

Лёгкая утилита яркости для **KDE Plasma 6 / Wayland** с тремя режимами:

* **яркость монитора** — 0–100 %: DDC/CI для внешних мониторов, KWin или подсветка (`/sys/class/backlight`, `brightnessctl`) для ноутбуков;
* **дополнительное затемнение** — 0–90 % чёрным слоем поверх всех окон: экран можно сделать **темнее аппаратного минимума**;
* **контрастность** — 0–100 %: DDC/CI (VCP 12) для внешних мониторов и программная ICC-кривая через KWin для ноутбуков и экранов без DDC/CI.

Настройки — свои у каждого монитора: выберите его в списке в окне.

Слой рисуется через `zwlr_layer_shell_v1` (`LayerOverlay`), полностью прозрачен для мыши и клавиатуры и работает поверх обычных и полноэкранных окон. KDE рисует его без перехвата ввода, клики проходят сквозь.

![Скриншот](docs/screenshot.png)

| Светлая тема | Тёмная тема |
| --- | --- |
| ![Светлая тема](docs/screenshot-light.png) | ![Тёмная тема](docs/screenshot-dark.png) |

![Дополнительное затемнение: 0 % и 45 %](docs/dimming-demo.png)

## Возможности

* Ползунки яркости монитора, контрастности и затемнения, кнопка «Сброс», индикатор активного бэкенда (DDC/CI, KWin или Backlight).
* Несколько мониторов: у каждого свои яркость, контраст и затемнение; выбор монитора в окне.
* Кнопка «Перезапустить PowerDevil» — если яркость «залипла» или KDE её сбросил.
* Иконка в системном лотке: «Открыть», «Сброс», «Выход», текущие значения в заголовке.
* Закрытие окна прячет его в лоток, приложение продолжает работать.
* Один экземпляр: повторный запуск передаёт команду уже работающему процессу.
* Галочка «Автозапуск при входе в систему» — приложение стартует свёрнутым в лоток. Окно фиксированного размера: развернуть на весь экран нельзя.
* CLI-команды — удобно повесить на глобальные горячие клавиши.
* Без root, без патчей KDE и без фоновых эффектов композитора. В покое — 0 % CPU.

## Требования

* KDE Plasma 6, сессия **Wayland** (на X11 слой не работает);
* `ddcutil` — для внешних мониторов по DDC/CI (не обязателен: без него используются KWin и подсветка);
* `brightnessctl` — необязательный, для подсветки ноутбука;
* `PySide6` (Qt 6 Quick);
* QML-модули: `kirigami`, `layer-shell-qt`, `qqc2-desktop-style`;
* для иконки в лотке: `libayatana-appindicator`, `python-gobject`, `gtk3` (без них приложение работает, но без трея).

Arch Linux:

```bash
sudo pacman -S --needed ddcutil pyside6 kirigami layer-shell-qt \
    qqc2-desktop-style libayatana-appindicator python-gobject gtk3
```

Debian / Ubuntu (для установки из исходников; `.deb` подтянет зависимости сам):

```bash
sudo apt install ddcutil brightnessctl python3-pyside6.qml \
    qml6-module-org-kde-kirigami qml6-module-org-kde-layershell \
    qml6-module-qtquick-controls qml6-module-qtquick-layouts \
    libayatana-appindicator3-1 python3-gi gir1.2-ayatanaappindicator3-0.1
```

Fedora (`.rpm` подтянет зависимости сам):

```bash
sudo dnf install ddcutil brightnessctl python3-pyside6 kf6-kirigami \
    layer-shell-qt qqc2-desktop-style libayatana-appindicator-gtk3 \
    python3-gobject gtk3
```

Проверьте, что монитор отвечает по DDC/CI:

```bash
ddcutil detect
ddcutil getvcp 10
```

## Установка

```bash
git clone https://github.com/emflekw/brightness-plus.git
cd brightness-plus
./install.sh
```

Скрипт кладёт файлы в `~/.local/share/brightness-plus`, создаёт команду
`~/.local/bin/brightness-plus` и пункт «Яркость+» в меню приложений.
Убедитесь, что `~/.local/bin` есть в `PATH`.

## Готовые пакеты

В [релизах](https://github.com/emflekw/brightness-plus/releases) лежат готовые сборки:

* `Brightness_1.1.0_all.deb` — Debian/Ubuntu: `sudo apt install ./Brightness_1.1.0_all.deb`
* `Brightness-1.1.0-1.noarch.rpm` — Fedora/openSUSE: `sudo dnf install ./Brightness-1.1.0-1.noarch.rpm`
* `brightness-plus-1.1.0-1-any.pkg.tar.zst` — Arch Linux: `sudo pacman -U ./brightness-plus-1.1.0-1-any.pkg.tar.zst`
* `Brightness-1.1.0.tar.gz` — переносимый архив: `tar -xzf Brightness-1.1.0.tar.gz && cd brightness-plus-1.1.0 && ./install.sh`

Контрольные суммы — в `SHA256SUMS`.

## Использование

Откройте «Яркость+» из меню приложений или запустите:

```bash
brightness-plus
```

* **Монитор** — выберите монитор в списке; у каждого хранятся свои яркость, контраст и затемнение.
* **Яркость монитора** — DDC/CI для внешнего монитора, KWin или подсветка для ноутбука.
* **Контрастность** — DDC/CI (VCP 12) для внешнего монитора, программная ICC-кривая для ноутбука. При старте считывается текущий контраст монитора и запоминается как значение по умолчанию.
* **Доп. затемнение** — чёрный слой; сильнее, чем умеет штатный ползунок KDE. С контрастом не конфликтует.
* **Сброс** — все мониторы: яркость 100 %, затемнение 0 %, контраст — к значению, считанному при старте.
* **Перезапустить PowerDevil** — `systemctl --user restart plasma-powerdevil.service`.

Значения затемнения не сохраняются между запусками — после выхода экран возвращается к обычному виду. Контраст внешнего монитора живёт в самом мониторе, ICC-профиль удаляется при выходе.

### Горячие клавиши

«Системные настройки → Сочетания клавиш → Команда»:

```bash
brightness-plus up 10      # ярче на 10 %
brightness-plus down 10    # темнее на 10 %
brightness-plus set 70     # яркость монитора 70 %
brightness-plus contrast 70 # контрастность 70 %
brightness-plus dim 40     # затемнение 40 %
brightness-plus monitor 2  # выбрать монитор (1..N)
brightness-plus reset      # всё по умолчанию
brightness-plus powerdevil # перезапустить PowerDevil
brightness-plus show       # открыть окно
brightness-plus quit       # выйти
```

## Как это работает

* **Яркость** пишется командой `ddcutil --display N setvcp 10 V` и проверяется чтением `getvcp 10`; при занятой шине — до трёх повторов. Если выхода нет в `ddcutil` (ноутбук, экран без DDC/CI), I2C не трогается: используется `kscreenctl`/`kscreen-doctor`, затем `/sys/class/backlight` или `brightnessctl`.
* **Контраст** для DDC/CI-монитора пишется в VCP 12 с проверкой чтением. Для ноутбука и экранов без DDC/CI создаётся временный ICC-профиль с кривой контраста, который ставится через `kscreenctl … set-icc-profile` (аналог `kscreen-doctor output.<NAME>.iccProfilePath`); при выходе исходный профиль восстанавливается.
* **Мониторы** сопоставляются так: выходы KWin (`kscreenctl list-outputs --json`) связываются с DDC-дисплеями по DRM-коннектору (`card1-HDMI-A-1` → `HDMI-A-1`). Для каждого монитора — свой номер DDC и свой слой затемнения.
* **Задержки и блокировки** — ползунок срабатывает с debounce 180 мс, все вызовы `ddcutil` идут через один лок с повторами при занятости шины (конфликт с PowerDevil).
* **Затемнение** — полноэкранное окно Wayland с `zwlr_layer_shell_v1` на слое `overlay`. Включён `Qt.WindowTransparentForInput`, а регион ввода оставлен пустым, поэтому слой не перехватывает клики. Для полупрозрачности вызывается `QQuickWindow.setDefaultAlphaBuffer(True)` до создания окон.
* **Трей** — StatusNotifierItem через `libayatana-appindicator`: штатный `QSystemTrayIcon` на Wayland в Plasma не регистрируется.

## Ограничения

* Только Wayland и KDE Plasma 6 (используется `org.kde.layershell`).
* Качество и доступность DDC/CI зависят от монитора, кабеля и порта.
* Программный контраст на ноутбуке — это ICC-кривая: он работает, пока KWin применяет цветовой профиль, и не меняет физическую подсветку матрицы. На HDR-экранах поведение может отличаться.
* Мультимониторный режим проверен только на одном экране: второй монитор умер, поэтому работу двух дисплеев одновременно проверить не удалось. Код рассчитан на несколько мониторов, но это не тестировалось. Помянем.

## Удаление

```bash
# из папки репозитория — или, если она удалена:
./uninstall.sh
~/.local/share/brightness-plus/uninstall.sh

# пакеты:
sudo apt remove brightness-plus    # Debian / Ubuntu
sudo dnf remove brightness-plus    # Fedora
sudo pacman -R brightness-plus     # Arch Linux
```

## Лицензия

MIT — см. [LICENSE](LICENSE).
