# Brightness+ (Яркость+)

[English](README.en.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · **Español** · [Português (Brasil)](README.pt-BR.md) · [Русский](README.md) · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> Hecho por diversión y vibe-codeado con **DeepSeek V4.1 Flash**. No te lo tomes demasiado en serio 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

Una utilidad de brillo ligera para **KDE Plasma 6 / Wayland** con tres modos:

* **brillo del monitor** — directamente por DDC/CI, 0–100 % (el mismo rango que el control de KDE, pero con verificación de escritura);
* **atenuación adicional** — una capa negra del 0–90 % sobre todas las ventanas: se puede ir **por debajo del mínimo del hardware**;
* **aclarado adicional** — una capa blanca del 0–50 %: se puede ir **por encima del máximo del hardware** (a costa de un contraste algo menor).

Los ajustes son por monitor: elígelo en la lista de la ventana.

La capa se dibuja mediante `zwlr_layer_shell_v1` (`LayerOverlay`), es totalmente transparente al ratón y al teclado y se muestra sobre ventanas normales y a pantalla completa. KDE la dibuja sin capturar la entrada, así que los clics la atraviesan.

![Captura de pantalla](docs/screenshot.png)

## Funciones

* Controles de brillo del monitor, atenuación y aclarado, botón «Restablecer» y estado de DDC/CI.
* Varios monitores: cada uno tiene su propio brillo, atenuación y aclarado; elige el monitor en la ventana.
* Botón «Reiniciar PowerDevil» — si el brillo se «queda bloqueado» o KDE lo restablece.
* Icono en la bandeja del sistema: «Abrir», «Restablecer», «Salir», con los valores actuales en el título.
* Al cerrar la ventana se oculta en la bandeja y la aplicación sigue funcionando.
* Instancia única: al volver a iniciarla, envía el comando al proceso que ya está en marcha.
* Casilla «Iniciar automáticamente al iniciar sesión» — inicia la aplicación minimizada en la bandeja. La ventana tiene tamaño fijo y no se puede maximizar.
* Comandos CLI — cómodos para atajos de teclado globales.
* Sin root, sin parches de KDE y sin efectos de fondo del compositor. En reposo: 0 % de CPU.

## Requisitos

* KDE Plasma 6, sesión **Wayland** (la capa no funciona en X11);
* `ddcutil` — acceso al brillo del monitor;
* `PySide6` (Qt 6 Quick);
* módulos QML: `kirigami`, `layer-shell-qt`, `qqc2-desktop-style`;
* para el icono de la bandeja: `libayatana-appindicator`, `python-gobject`, `gtk3` (sin ellos la app funciona, pero sin icono).

Arch Linux:

```bash
sudo pacman -S --needed ddcutil pyside6 kirigami layer-shell-qt \
    qqc2-desktop-style libayatana-appindicator python-gobject gtk3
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

* `Brightness_1.0.0_all.deb` — Debian/Ubuntu: `sudo apt install ./Brightness_1.0.0_all.deb`
* `Brightness-1.0.0-1.noarch.rpm` — Fedora/openSUSE: `sudo dnf install ./Brightness-1.0.0-1.noarch.rpm`
* `brightness-plus-1.0.0-1-any.pkg.tar.zst` — Arch Linux: `sudo pacman -U ./brightness-plus-1.0.0-1-any.pkg.tar.zst`
* `Brightness-1.0.0.tar.gz` — archivo portable: `tar -xzf Brightness-1.0.0.tar.gz && cd brightness-plus-1.0.0 && ./install.sh`

Las sumas de comprobación están en `SHA256SUMS`.

## Uso

Abre «Яркость+» desde el menú de aplicaciones o ejecuta:

```bash
brightness-plus
```

* **Monitor** — elige un monitor en la lista; cada uno conserva su brillo, atenuación y aclarado.
* **Brillo del monitor** — brillo del hardware por DDC/CI.
* **Atenuación adicional** — capa negra; más oscuro de lo que permite el control de KDE.
* **Aclarado adicional** — capa blanca; más brillante que el máximo del hardware. Atenuación y aclarado son mutuamente excluyentes.
* **Restablecer** — todos los monitores: 100 %, atenuación y aclarado a 0 %.
* **Reiniciar PowerDevil** — `systemctl --user restart plasma-powerdevil.service`.

Los valores de atenuación/aclarado no se guardan entre ejecuciones — al salir, la pantalla vuelve a la normalidad.

### Atajos de teclado

«Configuración del sistema → Atajos → Comando»:

```bash
brightness-plus up 10      # 10 % más de brillo
brightness-plus down 10    # 10 % menos de brillo
brightness-plus set 70     # brillo del monitor 70 %
brightness-plus dim 40     # atenuación 40 %
brightness-plus boost 25   # aclarado 25 %
brightness-plus monitor 2  # elegir monitor (1..N)
brightness-plus reset      # todo por defecto
brightness-plus powerdevil # reiniciar PowerDevil
brightness-plus show       # abrir la ventana
brightness-plus quit       # salir
```

## Cómo funciona

* **El brillo del monitor** se escribe con `ddcutil --display N setvcp 10 V` y se verifica leyendo `getvcp 10`; si falla, se reintenta y luego se usa `kscreen-doctor` como alternativa.
* **Los monitores** se emparejan así: las salidas de KWin (`kscreen-doctor -j`) se vinculan con las pantallas DDC por el conector DRM (`card1-HDMI-A-1` → `HDMI-A-1`). Cada monitor tiene su propio número DDC y su propia capa de atenuación.
* **Atenuación/aclarado** — una ventana Wayland a pantalla completa con `zwlr_layer_shell_v1` en la capa `overlay`. `Qt.WindowTransparentForInput` está activado y la región de entrada se deja vacía, así que la capa no intercepta clics. Para la semitransparencia se llama a `QQuickWindow.setDefaultAlphaBuffer(True)` antes de crear las ventanas.
* **Bandeja** — un StatusNotifierItem mediante `libayatana-appindicator`: el `QSystemTrayIcon` integrado de Qt no se registra en Wayland con Plasma.

## Limitaciones

* Solo Wayland y KDE Plasma 6 (usa `org.kde.layershell`).
* La calidad y disponibilidad de DDC/CI dependen del monitor, el cable y el puerto.
* El aclarado por software eleva el nivel de negro, así que el contraste baja un poco — es una limitación física de este enfoque.
* El modo multimonitor solo se probó en una pantalla: el segundo monitor murió, así que no se pudo verificar el funcionamiento de dos pantallas a la vez. El código admite varios monitores, pero no se ha probado. Помянем.

## Desinstalación

```bash
./uninstall.sh
```

## Licencia

MIT — consulta [LICENSE](LICENSE).
