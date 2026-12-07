# Brightness+ (Яркость+)

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · **Español** · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> Hecho por diversión y vibe-codeado con **DeepSeek V4.1 Flash**. No te lo tomes demasiado en serio 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

Una utilidad de brillo ligera para **KDE Plasma 6 & GNOME / Wayland** con tres modos:

* **brillo del monitor** — 0–100 %: DDC/CI para monitores externos, KWin o la retroiluminación (`/sys/class/backlight`, `brightnessctl`) para portátiles;
* **atenuación adicional** — una capa negra del 0–90 % sobre todas las ventanas: se puede ir **por debajo del mínimo del hardware**;
* **contraste** — 0–100 %: DDC/CI (VCP 12) para monitores externos y una curva ICC por software mediante KWin para portátiles y pantallas sin DDC/CI.

Los ajustes son por monitor: elígelo en la lista de la ventana.

La capa se dibuja mediante `zwlr_layer_shell_v1` (`LayerOverlay`), es totalmente transparente al ratón y al teclado y se muestra sobre ventanas normales y a pantalla completa. KDE la dibuja sin capturar la entrada, así que los clics la atraviesan.

![Captura de pantalla](docs/screenshot.png)

![Modo GNOME](docs/screenshot-gnome.png)

## Funciones

* Controles de brillo del monitor, contraste y atenuación, botón «Restablecer» e indicador del backend activo (DDC/CI, KWin o Backlight).
* Varios monitores: cada uno tiene su propio brillo, contraste y atenuación; elige el monitor en la ventana.
* Botón «Reiniciar PowerDevil» — si el brillo se «queda bloqueado» o KDE lo restablece.
* Icono en la bandeja del sistema: «Abrir», «Restablecer», «Salir», con los valores actuales en el título.
* Al cerrar la ventana se oculta en la bandeja y la aplicación sigue funcionando.
* Instancia única: al volver a iniciarla, envía el comando al proceso que ya está en marcha.
* Casilla «Iniciar automáticamente al iniciar sesión» — inicia la aplicación minimizada en la bandeja. La ventana tiene tamaño fijo y no se puede maximizar.
* Comandos CLI — cómodos para atajos de teclado globales.
* Sin root, sin parches de KDE y sin efectos de fondo del compositor. En reposo: 0 % de CPU.

## Requisitos

* KDE Plasma 6 o GNOME, sesión **Wayland** (la capa no funciona en X11);
* `ddcutil` — monitores externos por DDC/CI (obligatorio en GNOME; en KDE, sin él se usan KWin y la retroiluminación);
* `brightnessctl` — opcional, para la retroiluminación de portátiles;
* `PySide6` (Qt 6 Quick);
* `colord` — contraste ICC en GNOME;
* módulos QML: `layer-shell-qt` (KDE, opcional), `qqc2-desktop-style` (KDE, opcional);
* para el icono de la bandeja: `libayatana-appindicator`, `python-gobject`, `gtk3` (sin ellos la app funciona, pero sin icono).

Arch Linux:

```bash
sudo pacman -S --needed ddcutil pyside6 colord \
    libayatana-appindicator python-gobject gtk3
# optional on KDE:
sudo pacman -S --needed layer-shell-qt qqc2-desktop-style
```

Debian / Ubuntu (para instalar desde el código fuente; el `.deb` instala las dependencias automáticamente):

```bash
sudo apt install ddcutil brightnessctl python3-pyside6.qml colord \
    qml6-module-qtquick-controls qml6-module-qtquick-layouts \
    libayatana-appindicator3-1 python3-gi gir1.2-ayatanaappindicator3-0.1
# optional on KDE:
sudo apt install qml6-module-org-kde-layershell
```

Fedora (el `.rpm` instala las dependencias automáticamente):

```bash
sudo dnf install ddcutil brightnessctl python3-pyside6 colord \
    libayatana-appindicator-gtk3 python3-gobject gtk3
# optional on KDE:
sudo dnf install layer-shell-qt qqc2-desktop-style
```

Comprueba que el monitor responde por DDC/CI:

```bash
ddcutil detect
ddcutil getvcp 10
```

## Instalación

```bash
git clone https://github.com/emflekw/brightness-plus.git
cd brightness-plus
./install.sh
```

El script copia los archivos a `~/.local/share/brightness-plus`, crea el
comando `~/.local/bin/brightness-plus` y añade una entrada «Яркость+» al menú
de aplicaciones. Asegúrate de que `~/.local/bin` esté en el `PATH`.

## Paquetes listos

En las [releases](https://github.com/emflekw/brightness-plus/releases) hay paquetes ya compilados:

* `Brightness_1.2.2_all.deb` — Debian/Ubuntu: `sudo apt install ./Brightness_1.2.2_all.deb`
* `Brightness-1.2.2-1.noarch.rpm` — Fedora/openSUSE: `sudo dnf install ./Brightness-1.2.2-1.noarch.rpm`
* `brightness-plus-1.2.2-1-any.pkg.tar.zst` — Arch Linux: `sudo pacman -U ./brightness-plus-1.2.2-1-any.pkg.tar.zst`
* `Brightness-1.2.2.tar.gz` — archivo portable: `tar -xzf Brightness-1.2.2.tar.gz && cd brightness-plus-1.2.2 && ./install.sh`

Las sumas de comprobación están en `SHA256SUMS`.

## Uso

Abre «Яркость+» desde el menú de aplicaciones o ejecuta:

```bash
brightness-plus
```

* **Monitor** — elige un monitor en la lista; cada uno conserva su brillo, contraste y atenuación.
* **Brillo del monitor** — DDC/CI para un monitor externo, KWin o retroiluminación para un portátil.
* **Contraste** — DDC/CI (VCP 12) para un monitor externo, curva ICC por software para un portátil. Al iniciar se lee el contraste actual y se guarda como valor predeterminado.
* **Atenuación adicional** — capa negra; más oscuro de lo que permite el control de KDE. No entra en conflicto con el contraste.
* **Restablecer** — todos los monitores: brillo 100 %, atenuación 0 %, contraste al valor leído al iniciar.
* **Reiniciar PowerDevil** — `systemctl --user restart plasma-powerdevil.service`.

Los valores de atenuación no se guardan entre ejecuciones — al salir, la pantalla vuelve a la normalidad. El contraste de un monitor externo se queda en el monitor; el perfil ICC se elimina al salir.

### Atajos de teclado

«Configuración del sistema → Atajos → Comando»:

```bash
brightness-plus up 10      # 10 % más de brillo
brightness-plus down 10    # 10 % menos de brillo
brightness-plus set 70     # brillo del monitor 70 %
brightness-plus dim 40     # atenuación 40 %
brightness-plus contrast 70 # contraste 70 %
brightness-plus monitor 2  # elegir monitor (1..N)
brightness-plus reset      # todo por defecto
brightness-plus powerdevil # reiniciar PowerDevil
brightness-plus show       # abrir la ventana
brightness-plus quit       # salir
```

## Cómo funciona

* **El brillo** se escribe con `ddcutil --display N setvcp 10 V` y se verifica leyendo `getvcp 10`; si el bus está ocupado, hasta tres reintentos. Si una salida no está en `ddcutil` (portátil, pantalla sin DDC/CI), no se toca el I2C: se usa `kscreenctl`/`kscreen-doctor` y luego `/sys/class/backlight` o `brightnessctl`.
* **El contraste** se escribe en VCP 12 para monitores DDC/CI y se verifica leyendo. Para portátiles y pantallas sin DDC/CI se crea un perfil ICC temporal con la curva de contraste y se aplica con `kscreenctl … set-icc-profile` (equivalente a `kscreen-doctor output.<NAME>.iccProfilePath`); al salir se restaura el perfil original.
* **Los monitores** se emparejan así: las salidas de KWin (`kscreenctl list-outputs --json`) se vinculan con las pantallas DDC por el conector DRM (`card1-HDMI-A-1` → `HDMI-A-1`). Cada monitor tiene su propio número DDC y su propia capa de atenuación.
* **Antirrebote y bloqueo** — el control tiene 180 ms de antirrebote, todas las llamadas a `ddcutil` comparten un bloqueo y se reintentan cuando el bus está ocupado (conflicto con PowerDevil).
* **Atenuación** — una ventana Wayland a pantalla completa con `zwlr_layer_shell_v1` en la capa `overlay`. `Qt.WindowTransparentForInput` está activado y la región de entrada se deja vacía, así que la capa no intercepta clics. Para la semitransparencia se llama a `QQuickWindow.setDefaultAlphaBuffer(True)` antes de crear las ventanas.
* **Bandeja** — un StatusNotifierItem mediante `libayatana-appindicator`: el `QSystemTrayIcon` integrado de Qt no se registra en Wayland con Plasma.

## Limitaciones

* Solo Wayland: KDE Plasma 6 o GNOME.
* En GNOME, el brillo de monitores externos necesita `ddcutil`. Sin él, la atenuación sigue funcionando.
* **El contraste por software puede causar artefactos en algunos monitores.** En paneles LG y similares, reducir el contraste mediante la curva ICC/VCGT puede producir bandas o una imagen lavada; 100 % es el valor seguro.
* La calidad y disponibilidad de DDC/CI dependen del monitor, el cable y el puerto.
* El contraste por software en portátiles es una curva ICC: solo actúa mientras KWin aplica el perfil de color y no cambia la retroiluminación física del panel. En pantallas HDR el comportamiento puede ser distinto.
* Probado en Arch Linux / CachyOS con KDE Plasma 6 y GNOME Wayland, incluidos dos monitores. Otras distribuciones se compilan desde las mismas fuentes, pero el autor no las ha probado: una persona con IA no puede probar físicamente todas las distribuciones.

## Desinstalación

```bash
# desde la carpeta del repositorio — o, si ya no existe:
./uninstall.sh
~/.local/share/brightness-plus/uninstall.sh

# paquetes:
sudo apt remove brightness-plus    # Debian / Ubuntu
sudo dnf remove brightness-plus    # Fedora
sudo pacman -R brightness-plus     # Arch Linux
```

## Licencia

MIT — consulta [LICENSE](LICENSE).
