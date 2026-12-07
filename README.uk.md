# Brightness+ (Яскравість+)

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md) · **Українська** · [🤡 Рофлянский](README.rofl.md)

> Зроблено по приколу й навайбкожено з **DeepSeek V4.1 Flash**. Не сприймайте надто серйозно 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

Легка утиліта яскравості для **KDE Plasma 6 & GNOME / Wayland** із трьома режимами:

* **яскравість монітора** — 0–100 %: DDC/CI для зовнішніх моніторів, KWin або підсвічування (`/sys/class/backlight`, `brightnessctl`) для ноутбуків;
* **додаткове затемнення** — 0–90 % чорним шаром поверх усіх вікон: екран можна зробити **темнішим за апаратний мінімум**;
* **контрастність** — 0–100 %: DDC/CI (VCP 12) для зовнішніх моніторів і програмна ICC-крива через KWin для ноутбуків та екранів без DDC/CI.

Налаштування — свої для кожного монітора: виберіть його у списку у вікні.

Шар малюється через `zwlr_layer_shell_v1` (`LayerOverlay`), повністю прозорий для миші й клавіатури та працює поверх звичайних і повноекранних вікон. KDE малює його без перехоплення введення, кліки проходять крізь.

![Скриншот](docs/screenshot.png)

![Режим GNOME](docs/screenshot-gnome.png)

## Можливості

* Повзунки яскравості монітора, контрастності й затемнення, кнопка «Скинути», індикатор активного бекенду (DDC/CI, KWin або Backlight).
* Кілька моніторів: у кожного свої яскравість, контраст і затемнення; вибір монітора у вікні.
* Кнопка «Перезапустити PowerDevil» — якщо яскравість «залипла» або KDE її скинула.
* Іконка в системному лотку: «Відкрити», «Скинути», «Вийти», поточні значення в заголовку.
* Закриття вікна ховає його в лоток, застосунок продовжує працювати.
* Один екземпляр: повторний запуск передає команду вже запущеному процесу.
* Пункт «Автозапуск під час входу в систему» — застосунок стартує згорнутим у лоток. Вікно фіксованого розміру: розгорнути на весь екран не можна.
* CLI-команди — зручно повісити на глобальні гарячі клавіші.
* Без root, без патчів KDE і без фонових ефектів композитора. У спокої — 0 % CPU.

## Вимоги

* KDE Plasma 6 або GNOME, сесія **Wayland** (на X11 шар не працює);
* `ddcutil` — зовнішні монітори через DDC/CI (у GNOME обов'язковий; у KDE без нього використовуються KWin і підсвічування);
* `brightnessctl` — необов'язковий, для підсвічування ноутбука;
* `PySide6` (Qt 6 Quick);
* `colord` — ICC-контраст у GNOME;
* QML-модулі: `layer-shell-qt` (KDE, необов'язково), `qqc2-desktop-style` (KDE, необов'язково);
* для іконки в лотку: `libayatana-appindicator`, `python-gobject`, `gtk3` (без них застосунок працює, але без лотка).

Arch Linux:

```bash
sudo pacman -S --needed ddcutil pyside6 colord \
    libayatana-appindicator python-gobject gtk3
# optional on KDE:
sudo pacman -S --needed layer-shell-qt qqc2-desktop-style
```

Debian / Ubuntu (для встановлення з вихідного коду; `.deb` підтягне залежності сам):

```bash
sudo apt install ddcutil brightnessctl python3-pyside6.qml colord \
    qml6-module-qtquick-controls qml6-module-qtquick-layouts \
    libayatana-appindicator3-1 python3-gi gir1.2-ayatanaappindicator3-0.1
# optional on KDE:
sudo apt install qml6-module-org-kde-layershell
```

Fedora (`.rpm` підтягне залежності сам):

```bash
sudo dnf install ddcutil brightnessctl python3-pyside6 colord \
    libayatana-appindicator-gtk3 python3-gobject gtk3
# optional on KDE:
sudo dnf install layer-shell-qt qqc2-desktop-style
```

Перевірте, що монітор відповідає через DDC/CI:

```bash
ddcutil detect
ddcutil getvcp 10
```

## Встановлення

```bash
git clone https://github.com/emflekw/brightness-plus.git
cd brightness-plus
./install.sh
```

Скрипт кладе файли в `~/.local/share/brightness-plus`, створює команду
`~/.local/bin/brightness-plus` і пункт «Яркость+» у меню застосунків.
Переконайтеся, що `~/.local/bin` є в `PATH`.

## Готові пакети

У [релізах](https://github.com/emflekw/brightness-plus/releases) є готові збірки:

* `Brightness_1.2.2_all.deb` — Debian/Ubuntu: `sudo apt install ./Brightness_1.2.2_all.deb`
* `Brightness-1.2.2-1.noarch.rpm` — Fedora/openSUSE: `sudo dnf install ./Brightness-1.2.2-1.noarch.rpm`
* `brightness-plus-1.2.2-1-any.pkg.tar.zst` — Arch Linux: `sudo pacman -U ./brightness-plus-1.2.2-1-any.pkg.tar.zst`
* `Brightness-1.2.2.tar.gz` — переносний архів: `tar -xzf Brightness-1.2.2.tar.gz && cd brightness-plus-1.2.2 && ./install.sh`

Контрольні суми — у `SHA256SUMS`.

## Використання

Відкрийте «Яркость+» з меню застосунків або запустіть:

```bash
brightness-plus
```

* **Монітор** — виберіть монітор зі списку; у кожного зберігаються свої яскравість, контраст і затемнення.
* **Яскравість монітора** — DDC/CI для зовнішнього монітора, KWin або підсвічування для ноутбука.
* **Контрастність** — DDC/CI (VCP 12) для зовнішнього монітора, програмна ICC-крива для ноутбука. Під час старту зчитується поточний контраст і запам'ятовується як типове значення.
* **Додаткове затемнення** — чорний шар; темніше, ніж уміє штатний повзунок KDE. З контрастом не конфліктує.
* **Скинути** — усі монітори: яскравість 100 %, затемнення 0 %, контраст — до значення, зчитаного під час старту.
* **Перезапустити PowerDevil** — `systemctl --user restart plasma-powerdevil.service`.

Значення затемнення не зберігаються між запусками — після виходу екран повертається до звичайного вигляду. Контраст зовнішнього монітора живе в самому моніторі, ICC-профіль видаляється під час виходу.

### Гарячі клавіші

«Системні налаштування → Комбінації клавіш → Команда»:

```bash
brightness-plus up 10      # яскравіше на 10 %
brightness-plus down 10    # темніше на 10 %
brightness-plus set 70     # яскравість монітора 70 %
brightness-plus dim 40     # затемнення 40 %
brightness-plus contrast 70 # контрастність 70 %
brightness-plus monitor 2  # вибрати монітор (1..N)
brightness-plus reset      # усе за замовчуванням
brightness-plus powerdevil # перезапустити PowerDevil
brightness-plus show       # відкрити вікно
brightness-plus quit       # вийти
```

## Як це працює

* **Яскравість** записується командою `ddcutil --display N setvcp 10 V` і перевіряється читанням `getvcp 10`; якщо шина зайнята — до трьох повторів. Якщо виходу немає в `ddcutil` (ноутбук, екран без DDC/CI), I2C не чіпається: використовується `kscreenctl`/`kscreen-doctor`, потім `/sys/class/backlight` або `brightnessctl`.
* **Контраст** для DDC/CI-монітора записується у VCP 12 з перевіркою читанням. Для ноутбука й екранів без DDC/CI створюється тимчасовий ICC-профіль із кривою контрасту, який ставиться через `kscreenctl … set-icc-profile` (аналог `kscreen-doctor output.<NAME>.iccProfilePath`); під час виходу початковий профіль відновлюється.
* **Монітори** зіставляються так: виходи KWin (`kscreenctl list-outputs --json`) пов'язуються з DDC-дисплеями за DRM-коннектором (`card1-HDMI-A-1` → `HDMI-A-1`). Для кожного монітора — свій номер DDC і свій шар затемнення.
* **Затримки та блокування** — повзунок спрацьовує з debounce 180 мс, усі виклики `ddcutil` ідуть через одне блокування з повторами, коли шина зайнята (конфлікт із PowerDevil).
* **Затемнення** — повноекранне вікно Wayland із `zwlr_layer_shell_v1` на шарі `overlay`. Увімкнено `Qt.WindowTransparentForInput`, а область введення залишена порожньою, тому шар не перехоплює кліки. Для напівпрозорості викликається `QQuickWindow.setDefaultAlphaBuffer(True)` до створення вікон.
* **Лоток** — StatusNotifierItem через `libayatana-appindicator`: штатний `QSystemTrayIcon` на Wayland у Plasma не реєструється.

## Обмеження

* Лише Wayland: KDE Plasma 6 або GNOME.
* У GNOME для яскравості зовнішніх моніторів потрібен `ddcutil`. Без нього затемнення все одно працює.
* **Програмний контраст може давати артефакти на деяких моніторах.** На LG та подібних матрицях зниження контрасту через ICC/VCGT може давати смуги або «вимиту» картинку; 100 % — безпечне значення.
* Якість і доступність DDC/CI залежать від монітора, кабелю й порту.
* Програмний контраст на ноутбуці — це ICC-крива: він діє, доки KWin застосовує кольоровий профіль, і не змінює фізичне підсвічування матриці. На HDR-екранах поведінка може відрізнятися.
* Перевірено на Arch Linux / CachyOS з KDE Plasma 6 і GNOME Wayland, зокрема з двома моніторами. Інші дистрибутиви збираються з тих самих джерел, але автор їх не тестував — одна людина зі ШІ фізично не може перевірити всі дистрибутиви.

## Видалення

```bash
# з папки репозиторію — або, якщо її вже видалено:
./uninstall.sh
~/.local/share/brightness-plus/uninstall.sh

# пакети:
sudo apt remove brightness-plus    # Debian / Ubuntu
sudo dnf remove brightness-plus    # Fedora
sudo pacman -R brightness-plus     # Arch Linux
```

## Ліцензія

MIT — див. [LICENSE](LICENSE).
