# Яркость+ (Brightness+)

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · **Русский** · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> Сделано по приколу и навайбкожено с **DeepSeek V4.1 Flash**. Не воспринимайте слишком серьёзно 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

[![KDE Store](https://img.shields.io/badge/KDE%20Store-Brightness--Plus-blue)](https://store.kde.org/p/2383546) [![OpenDesktop](https://img.shields.io/badge/OpenDesktop-Brightness--Plus-blue)](https://www.opendesktop.org/p/2383546)

Лёгкая утилита яркости для **KDE Plasma 6 и GNOME / Wayland** с тремя режимами:

* **яркость монитора** — 0–100 %: DDC/CI для внешних мониторов, KWin или GNOME для ноутбуков и подсветка (`/sys/class/backlight`, `brightnessctl`) как запасной вариант;
* **дополнительное затемнение** — 0–90 % ниже аппаратного минимума: слой layer-shell в KDE или гамма-кривая (VCGT) через colord в GNOME;
* **контрастность** — 0–100 %: DDC/CI (VCP 12) для внешних мониторов и программная ICC-кривая через KWin (KDE) или colord (GNOME) для ноутбуков и экранов без DDC/CI. **На некоторых мониторах (например, LG) программная контрастность может давать артефакты; 100 % — безопасное значение.**

Настройки — свои у каждого монитора: выберите его в списке в окне.

В KDE слой затемнения рисуется через `zwlr_layer_shell_v1` (`LayerOverlay`), полностью прозрачен для мыши и клавиатуры и работает поверх обычных и полноэкранных окон. В GNOME/Mutter layer-shell нет, поэтому затемнение и контраст применяются через гамма-LUT монитора временным ICC-профилем colord (тег VCGT). В обоих случаях клики не перехватываются.

![Скриншот](docs/screenshot.png)

| Светлая тема | Тёмная тема |
| --- | --- |
| ![Светлая тема](docs/screenshot-light.png) | ![Тёмная тема](docs/screenshot-dark.png) |

![Режим GNOME](docs/screenshot-gnome.png)

![Дополнительное затемнение: 0 % и 45 %](docs/dimming-demo.png)

## Возможности

* Ползунки яркости монитора, контрастности и затемнения, кнопка «Сброс», индикатор активного бэкенда (DDC/CI, KWin, GNOME или Backlight).
* Вкладка **«Настройки»**: режим рабочего стола «Авто / KDE Plasma / GNOME» и язык интерфейса (английский, русский, украинский, немецкий, французский, испанский, португальский, китайский, японский, корейский и шуточный «рофлянский»).
* Заметное предупреждение, что программная контрастность на некоторых мониторах может давать артефакты; 100 % — всегда безопасно.
* Несколько мониторов: у каждого свои яркость, контраст и затемнение; выбор монитора в окне.
* Кнопка «Перезапустить PowerDevil» в KDE — если яркость «залипла» или KDE её сбросила. В GNOME вместо неё кнопка «Обновить список мониторов».
* Иконка в системном лотке: «Открыть», «Сброс», «Выход», текущие значения в заголовке (в GNOME нужен AppIndicator-extension).
* Закрытие окна прячет его в лоток, приложение продолжает работать.
* Один экземпляр: повторный запуск передаёт команду уже работающему процессу.
* Галочка «Автозапуск при входе в систему» — приложение стартует свёрнутым в лоток. Окно фиксированного размера: развернуть на весь экран нельзя.
* CLI-команды — удобно повесить на глобальные горячие клавиши.
* Без root, без патчей KDE и без фоновых эффектов композитора. В покое — 0 % CPU.

## Требования

* KDE Plasma 6 или GNOME, сессия **Wayland** (затемнение — layer-shell в KDE и гамма-LUT colord в GNOME; X11 не поддерживается);
* `ddcutil` — для внешних мониторов по DDC/CI. В GNOME без него яркость внешнего монитора не изменить; в KDE есть запасной вариант через KWin;
* `brightnessctl` — необязательный, для подсветки ноутбука;
* `PySide6` (Qt 6 Quick);
* `colord` — для ICC-контраста и затемнения через гамма-LUT в GNOME;
* `layer-shell-qt` — для слоя KDE поверх панелей (необязательно: без него используется полноэкранное окно);
* для иконки в лотке: `libayatana-appindicator`, `python-gobject`, `gtk3` (без них приложение работает, но без трея).

Arch Linux / CachyOS:

```bash
sudo pacman -S --needed ddcutil pyside6 colord \
    libayatana-appindicator python-gobject gtk3
# необязательно для KDE:
sudo pacman -S --needed layer-shell-qt
```

Debian / Ubuntu (для установки из исходников; `.deb` подтянет зависимости сам):

```bash
sudo apt install ddcutil brightnessctl python3-pyside6.qml colord \
    qml6-module-qtquick-controls qml6-module-qtquick-layouts \
    libayatana-appindicator3-1 python3-gi gir1.2-ayatanaappindicator3-0.1
# необязательно для KDE:
sudo apt install qml6-module-org-kde-layershell
```

Fedora (`.rpm` подтянет зависимости сам):

```bash
sudo dnf install ddcutil brightnessctl python3-pyside6 colord \
    libayatana-appindicator-gtk3 python3-gobject gtk3
# необязательно для KDE:
sudo dnf install layer-shell-qt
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

* `Brightness_1.2.3_all.deb` — Debian/Ubuntu: `sudo apt install ./Brightness_1.2.3_all.deb`
* `Brightness-1.2.3-1.noarch.rpm` — Fedora/openSUSE: `sudo dnf install ./Brightness-1.2.3-1.noarch.rpm`
* `brightness-plus-1.2.3-1-any.pkg.tar.zst` — Arch Linux: `sudo pacman -U ./brightness-plus-1.2.3-1-any.pkg.tar.zst`
* `Brightness-1.2.3.tar.gz` — переносимый архив: `tar -xzf Brightness-1.2.3.tar.gz && cd brightness-plus-1.2.3 && ./install.sh`

Контрольные суммы — в `SHA256SUMS`.

## Использование

Откройте «Яркость+» из меню приложений или запустите:

```bash
brightness-plus
```

* **Монитор** — выберите монитор в списке; у каждого хранятся свои яркость, контраст и затемнение.
* **Яркость монитора** — DDC/CI для внешнего монитора, KWin/GNOME или подсветка для ноутбука.
* **Контрастность** — DDC/CI (VCP 12) для внешнего монитора, программная ICC-кривая для ноутбука (KWin в KDE, colord в GNOME). При старте считывается текущий контраст монитора и запоминается как значение по умолчанию. На некоторых мониторах (например, LG) программная контрастность может давать артефакты — держите там 100 %.
* **Доп. затемнение** — слой layer-shell в KDE или гамма-кривая (VCGT) через colord в GNOME; сильнее, чем умеет штатный ползунок рабочего стола. С контрастом не конфликтует.
* **Сброс** — все мониторы: яркость 100 %, затемнение 0 %, контраст — к значению, считанному при старте.
* **Настройки** — выбор «Авто / KDE Plasma / GNOME» и языка интерфейса. Смена режима перезапускает приложение, язык применяется сразу.
* **Перезапустить PowerDevil** — только KDE: `systemctl --user restart plasma-powerdevil.service`.
* **Обновить список мониторов** — только GNOME: перечитывает подключённые экраны после смены кабеля.

Значения затемнения не сохраняются между запусками — после выхода экран возвращается к обычному виду. Контраст внешнего монитора живёт в самом мониторе, ICC-профиль удаляется при выходе.

### Горячие клавиши

«Системные настройки → Сочетания клавиш → Команда» (KDE) или «Настройки → Клавиатура → Свои сочетания» (GNOME):

```bash
brightness-plus up 10      # ярче на 10 %
brightness-plus down 10    # темнее на 10 %
brightness-plus set 70     # яркость монитора 70 %
brightness-plus contrast 70 # контрастность 70 %
brightness-plus dim 40     # затемнение 40 %
brightness-plus monitor 2  # выбрать монитор (1..N)
brightness-plus refresh    # перечитать список мониторов
brightness-plus lang de    # язык интерфейса (en, ru, de, …)
brightness-plus desktop gnome # режим рабочего стола: auto|kde|gnome
brightness-plus reset      # всё по умолчанию
brightness-plus powerdevil # перезапустить PowerDevil (KDE)
brightness-plus show       # открыть окно
brightness-plus quit       # выйти
```

## Как это работает

* **Яркость** пишется командой `ddcutil --display N setvcp 10 V` и проверяется чтением `getvcp 10`; при занятой шине — до трёх повторов. Если выхода нет в `ddcutil` (ноутбук, экран без DDC/CI), I2C не трогается: в KDE используется `kscreenctl`/`kscreen-doctor`, в GNOME — `org.gnome.SettingsDaemon.Power.Screen`, затем `/sys/class/backlight` или `brightnessctl`.
* **Контраст** для DDC/CI-монитора пишется в VCP 12 с проверкой чтением. Для ноутбука и экранов без DDC/CI создаётся временный ICC-профиль с кривой контраста, который ставится через `kscreenctl … set-icc-profile` в KDE или `colormgr` в GNOME; при выходе исходный профиль восстанавливается. В GNOME Mutter применяет из профиля только тег **VCGT**, поэтому контраст и затемнение объединяются в нём.
* **Мониторы** сопоставляются так: выходы KWin (`kscreenctl list-outputs --json`) или экраны Qt в GNOME связываются с DDC-дисплеями по DRM-коннектору (`card1-HDMI-A-1` → `HDMI-1`). Для каждого монитора — свой номер DDC и своё состояние затемнения.
* **Задержки и блокировки** — ползунок срабатывает с debounce 180 мс, все вызовы `ddcutil` идут через один лок с повторами при занятости шины (конфликт с PowerDevil).
* **Затемнение** — в KDE полноэкранное окно Wayland с `zwlr_layer_shell_v1` на слое `overlay`. В GNOME/Mutter — временный ICC-профиль colord, чья кривая VCGT масштабирует гамма-LUT; исходный профиль восстанавливается при выходе и чинится при старте после падения. Для полупрозрачности вызывается `QQuickWindow.setDefaultAlphaBuffer(True)` до создания окон.
* **Трей** — StatusNotifierItem через `libayatana-appindicator`: штатный `QSystemTrayIcon` на Wayland не регистрируется. В GNOME для иконки нужно расширение AppIndicator.

## Ограничения

* Только Wayland: KDE Plasma 6 или GNOME. X11 не поддерживается.
* В GNOME для яркости внешнего монитора нужен `ddcutil` — у Mutter нет встроенного API для внешней яркости. Без `ddcutil` затемнение всё равно работает.
* Качество и доступность DDC/CI зависят от монитора, кабеля и порта. Некоторые мониторы принимают яркость, но игнорируют запись контраста (VCP 12) — тогда включается ICC-кривая.
* **Программная контрастность может давать артефакты на некоторых мониторах.** На LG и похожих матрицах снижение контраста через ICC/VCGT может давать полосы или «вымытую» картинку; 100 % — безопасное значение. Это ограничение монитора, а не ошибка приложения.
* Программный контраст на ноутбуке — это ICC-кривая: он работает, пока рабочий стол применяет цветовой профиль, и не меняет физическую подсветку матрицы. На HDR-экранах поведение может отличаться.
* Проверено на Arch Linux / CachyOS с KDE Plasma 6 и GNOME Wayland, в том числе с двумя мониторами. Остальные дистрибутивы собираются из тех же исходников, но автором не тестировались — один человек с ИИ физически не может проверить все дистрибутивы.

## Проверено на

* Arch Linux / CachyOS, KDE Plasma 6 Wayland;
* Arch Linux / CachyOS, GNOME Wayland (два монитора, DDC/CI-яркость, затемнение через гамма-LUT colord, контраст через colord).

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
