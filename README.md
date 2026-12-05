# Яркость+ (Brightness+)

[English](README.en.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · **Русский** · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> Сделано по приколу и навайбкожено с **DeepSeek V4.1 Flash**. Не воспринимайте слишком серьёзно 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

Лёгкая утилита яркости для **KDE Plasma 6 / Wayland** с тремя режимами:

* **яркость монитора** — напрямую по DDC/CI, 0–100 % (то же, что у штатного ползунка KDE, но с проверкой записи);
* **дополнительное затемнение** — 0–90 % чёрным слоем поверх всех окон: экран можно сделать **темнее аппаратного минимума**;
* **дополнительная подсветка** — 0–50 % белым слоем: экран можно сделать **ярче аппаратного максимума** (ценой небольшого снижения контраста).

Настройки — свои у каждого монитора: выберите его в списке в окне.

Слой рисуется через `zwlr_layer_shell_v1` (`LayerOverlay`), полностью прозрачен для мыши и клавиатуры и работает поверх обычных и полноэкранных окон. KDE рисует его без перехвата ввода, клики проходят сквозь.

![Скриншот](docs/screenshot.png)

## Возможности

* Ползунки яркости монитора, затемнения и подсветки, кнопка «Сброс», статус DDC/CI.
* Несколько мониторов: у каждого свои яркость, затемнение и подсветка; выбор монитора в окне.
* Кнопка «Перезапустить PowerDevil» — если яркость «залипла» или KDE её сбросил.
* Иконка в системном лотке: «Открыть», «Сброс», «Выход», текущие значения в заголовке.
* Закрытие окна прячет его в лоток, приложение продолжает работать.
* Один экземпляр: повторный запуск передаёт команду уже работающему процессу.
* Галочка «Автозапуск при входе в систему» — приложение стартует свёрнутым в лоток. Окно фиксированного размера: развернуть на весь экран нельзя.
* CLI-команды — удобно повесить на глобальные горячие клавиши.
* Без root, без патчей KDE и без фоновых эффектов композитора. В покое — 0 % CPU.

## Требования

* KDE Plasma 6, сессия **Wayland** (на X11 слой не работает);
* `ddcutil` — доступ к яркости монитора;
* `PySide6` (Qt 6 Quick);
* QML-модули: `kirigami`, `layer-shell-qt`, `qqc2-desktop-style`;
* для иконки в лотке: `libayatana-appindicator`, `python-gobject`, `gtk3` (без них приложение работает, но без трея).

Arch Linux:

```bash
sudo pacman -S --needed ddcutil pyside6 kirigami layer-shell-qt \
    qqc2-desktop-style libayatana-appindicator python-gobject gtk3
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

* `Brightness_1.0.0_all.deb` — Debian/Ubuntu: `sudo apt install ./Brightness_1.0.0_all.deb`
* `Brightness-1.0.0-1.noarch.rpm` — Fedora/openSUSE: `sudo dnf install ./Brightness-1.0.0-1.noarch.rpm`
* `brightness-plus-1.0.0-1-any.pkg.tar.zst` — Arch Linux: `sudo pacman -U ./brightness-plus-1.0.0-1-any.pkg.tar.zst`
* `Brightness-1.0.0.tar.gz` — переносимый архив: `tar -xzf Brightness-1.0.0.tar.gz && cd brightness-plus-1.0.0 && ./install.sh`

Контрольные суммы — в `SHA256SUMS`.

## Использование

Откройте «Яркость+» из меню приложений или запустите:

```bash
brightness-plus
```

* **Монитор** — выберите монитор в списке; у каждого хранятся свои яркость, затемнение и подсветка.
* **Яркость монитора** — аппаратная яркость по DDC/CI.
* **Доп. затемнение** — чёрный слой; сильнее, чем умеет штатный ползунок KDE.
* **Доп. подсветка** — белый слой; ярче аппаратного максимума. Затемнение и подсветка взаимоисключающие.
* **Сброс** — все мониторы: 100 %, затемнение и подсветка 0 %.
* **Перезапустить PowerDevil** — `systemctl --user restart plasma-powerdevil.service`.

Значения затемнения/подсветки не сохраняются между запусками — после выхода экран возвращается к обычному виду.

### Горячие клавиши

«Системные настройки → Сочетания клавиш → Команда»:

```bash
brightness-plus up 10      # ярче на 10 %
brightness-plus down 10    # темнее на 10 %
brightness-plus set 70     # яркость монитора 70 %
brightness-plus dim 40     # затемнение 40 %
brightness-plus boost 25   # подсветка 25 %
brightness-plus monitor 2  # выбрать монитор (1..N)
brightness-plus reset      # всё по умолчанию
brightness-plus powerdevil # перезапустить PowerDevil
brightness-plus show       # открыть окно
brightness-plus quit       # выйти
```

## Как это работает

* **Яркость монитора** пишется командой `ddcutil --display N setvcp 10 V` и проверяется чтением `getvcp 10`; при сбое — повтор, затем запасной путь через `kscreen-doctor`.
* **Мониторы** сопоставляются так: выходы KWin (`kscreen-doctor -j`) связываются с DDC-дисплеями по DRM-коннектору (`card1-HDMI-A-1` → `HDMI-A-1`). Для каждого монитора — свой номер DDC и свой слой затемнения.
* **Затемнение/подсветка** — полноэкранное окно Wayland с `zwlr_layer_shell_v1` на слое `overlay`. Включён `Qt.WindowTransparentForInput`, а регион ввода оставлен пустым, поэтому слой не перехватывает клики. Для полупрозрачности вызывается `QQuickWindow.setDefaultAlphaBuffer(True)` до создания окон.
* **Трей** — StatusNotifierItem через `libayatana-appindicator`: штатный `QSystemTrayIcon` на Wayland в Plasma не регистрируется.

## Ограничения

* Только Wayland и KDE Plasma 6 (используется `org.kde.layershell`).
* Качество и доступность DDC/CI зависят от монитора, кабеля и порта.
* Программная подсветка повышает чёрный уровень, поэтому контраст немного падает — это физическое ограничение подхода.
* Мультимониторный режим проверен только на одном экране: второй монитор умер, поэтому работу двух дисплеев одновременно проверить не удалось. Код рассчитан на несколько мониторов, но это не тестировалось. Помянем.

## Удаление

```bash
./uninstall.sh
```

## Лицензия

MIT — см. [LICENSE](LICENSE).
