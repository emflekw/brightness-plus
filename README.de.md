# Brightness+ (Яркость+)

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Deutsch** · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> Aus Spaß gebaut und mit **DeepSeek V4.1 Flash** vibe-coded. Bitte nicht zu ernst nehmen 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

Ein schlankes Helligkeitswerkzeug für **KDE Plasma 6 und GNOME / Wayland** mit drei Modi:

* **Monitorhelligkeit** — 0–100 %: externe Monitore über DDC/CI, Notebooks über KWin oder die Hintergrundbeleuchtung (`/sys/class/backlight`, `brightnessctl`);
* **zusätzliches Abdunkeln** — eine schwarze 0–90-%-Überlagerung über allen Fenstern: **dunkler als das Hardware-Minimum**;
* **Kontrast** — 0–100 %: externe Monitore über DDC/CI (VCP 12), Notebooks und Bildschirme ohne DDC/CI über eine softwarebasierte ICC-Kurve in KWin.

Die Einstellungen gelten pro Monitor: einfach im Fenster aus der Liste auswählen.

Die Überlagerung wird über `zwlr_layer_shell_v1` (`LayerOverlay`) gezeichnet, ist vollständig transparent für Maus und Tastatur und liegt über normalen sowie Vollbildfenstern. KDE zeichnet sie ohne Eingaben abzufangen, Klicks gehen durch.

![Screenshot](docs/screenshot.png)

![GNOME-Modus](docs/screenshot-gnome.png)

## Funktionen

* Regler für Monitorhelligkeit, Kontrast und Abdunkeln, «Zurücksetzen»-Button, Anzeige des aktiven Backends (DDC/CI, KWin oder Backlight).
* Mehrere Monitore: jeder hat eigene Helligkeit, Kontrast und Abdunkelung; Monitor im Fenster auswählen.
* «PowerDevil neu starten» — wenn die Helligkeit «hängt» oder KDE sie zurücksetzt.
* Symbol im Infobereich: «Öffnen», «Zurücksetzen», «Beenden», aktuelle Werte im Titel.
* Beim Schließen wird das Fenster in den Infobereich ausgeblendet, die App läuft weiter.
* Einzelinstanz: ein erneuter Start schickt den Befehl an den laufenden Prozess.
* Kontrollkästchen «Beim Anmelden automatisch starten» — startet die App minimiert im Infobereich. Das Fenster hat eine feste Größe und lässt sich nicht maximieren.
* CLI-Befehle — praktisch für globale Tastenkürzel.
* Kein Root, keine KDE-Patches, keine Hintergrundeffekte des Compositors. Im Leerlauf 0 % CPU.

## Voraussetzungen

* KDE Plasma 6 oder GNOME, **Wayland**-Sitzung (unter X11 funktioniert die Überlagerung nicht);
* `ddcutil` — externe Monitore über DDC/CI (unter GNOME erforderlich; unter KDE werden ohne es KWin und die Hintergrundbeleuchtung verwendet);
* `brightnessctl` — optional, für die Notebook-Hintergrundbeleuchtung;
* `PySide6` (Qt 6 Quick);
* `colord` — ICC-Kontrast unter GNOME;
* QML-Module: `layer-shell-qt` (KDE, optional), `qqc2-desktop-style` (KDE, optional);
* für das Infobereichssymbol: `libayatana-appindicator`, `python-gobject`, `gtk3` (ohne sie läuft die App, nur ohne Symbol).

Arch Linux:

```bash
sudo pacman -S --needed ddcutil pyside6 colord \
    libayatana-appindicator python-gobject gtk3
# optional on KDE:
sudo pacman -S --needed layer-shell-qt qqc2-desktop-style
```

Debian / Ubuntu (für Quellcode-Installationen; das `.deb` zieht Abhängigkeiten automatisch):

```bash
sudo apt install ddcutil brightnessctl python3-pyside6.qml colord \
    qml6-module-qtquick-controls qml6-module-qtquick-layouts \
    libayatana-appindicator3-1 python3-gi gir1.2-ayatanaappindicator3-0.1
# optional on KDE:
sudo apt install qml6-module-org-kde-layershell
```

Fedora (das `.rpm` zieht Abhängigkeiten automatisch):

```bash
sudo dnf install ddcutil brightnessctl python3-pyside6 colord \
    libayatana-appindicator-gtk3 python3-gobject gtk3
# optional on KDE:
sudo dnf install layer-shell-qt qqc2-desktop-style
```

Prüfen, ob der Monitor auf DDC/CI antwortet:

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

Das Skript kopiert die Dateien nach `~/.local/share/brightness-plus`, erstellt
den Befehl `~/.local/bin/brightness-plus` und fügt einen Eintrag «Яркость+»
im Anwendungsmenü hinzu. `~/.local/bin` muss im `PATH` liegen.

## Fertige Pakete

In den [Releases](https://github.com/emflekw/brightness-plus/releases) liegen fertige Pakete:

* `Brightness_1.2.2_all.deb` — Debian/Ubuntu: `sudo apt install ./Brightness_1.2.2_all.deb`
* `Brightness-1.2.2-1.noarch.rpm` — Fedora/openSUSE: `sudo dnf install ./Brightness-1.2.2-1.noarch.rpm`
* `brightness-plus-1.2.2-1-any.pkg.tar.zst` — Arch Linux: `sudo pacman -U ./brightness-plus-1.2.2-1-any.pkg.tar.zst`
* `Brightness-1.2.2.tar.gz` — portables Archiv: `tar -xzf Brightness-1.2.2.tar.gz && cd brightness-plus-1.2.2 && ./install.sh`

Prüfsummen stehen in `SHA256SUMS`.

## Benutzung

«Яркость+» im Anwendungsmenü öffnen oder starten:

```bash
brightness-plus
```

* **Monitor** — Monitor aus der Liste wählen; jeder behält eigene Helligkeit, Kontrast und Abdunkelung.
* **Monitorhelligkeit** — bei externen Monitoren DDC/CI, bei Notebooks KWin oder Hintergrundbeleuchtung.
* **Kontrast** — bei externen Monitoren DDC/CI (VCP 12), bei Notebooks eine softwarebasierte ICC-Kurve. Beim Start wird der aktuelle Kontrast gelesen und als Standardwert gemerkt.
* **Zusätzliches Abdunkeln** — schwarze Überlagerung; dunkler, als der KDE-Regler erlaubt. Kein Konflikt mit dem Kontrast.
* **Zurücksetzen** — alle Monitore: Helligkeit 100 %, Abdunkeln 0 %, Kontrast auf den beim Start gelesenen Wert.
* **PowerDevil neu starten** — `systemctl --user restart plasma-powerdevil.service`.

Abdunkelungswerte werden nicht gespeichert — nach dem Beenden ist der Bildschirm wieder normal. Der Kontrast externer Monitore bleibt im Monitor gespeichert; das ICC-Profil wird beim Beenden entfernt.

### Tastenkürzel

«Systemeinstellungen → Kurzbefehle → Befehl»:

```bash
brightness-plus up 10      # 10 % heller
brightness-plus down 10    # 10 % dunkler
brightness-plus set 70     # Monitorhelligkeit 70 %
brightness-plus dim 40     # Abdunkeln 40 %
brightness-plus contrast 70 # Kontrast 70 %
brightness-plus monitor 2  # Monitor wählen (1..N)
brightness-plus reset      # alles auf Standard
brightness-plus powerdevil # PowerDevil neu starten
brightness-plus show       # Fenster öffnen
brightness-plus quit       # beenden
```

## Wie es funktioniert

* **Helligkeit** wird mit `ddcutil --display N setvcp 10 V` geschrieben und per `getvcp 10` geprüft; bei belegtem Bus bis zu drei Versuche. Ist ein Ausgang nicht in `ddcutil` (Notebook, Bildschirm ohne DDC/CI), wird I2C nicht angefasst: stattdessen `kscreenctl`/`kscreen-doctor`, dann `/sys/class/backlight` oder `brightnessctl`.
* **Kontrast** wird bei DDC/CI-Monitoren in VCP 12 geschrieben und per Lesen geprüft. Für Notebooks und Bildschirme ohne DDC/CI wird ein temporäres ICC-Profil mit Kontrastkurve erzeugt und über `kscreenctl … set-icc-profile` (entspricht `kscreen-doctor output.<NAME>.iccProfilePath`) gesetzt; beim Beenden wird das ursprüngliche Profil wiederhergestellt.
* **Monitore** werden so zugeordnet: KWin-Ausgänge (`kscreenctl list-outputs --json`) werden über den DRM-Connector mit DDC-Displays verknüpft (`card1-HDMI-A-1` → `HDMI-A-1`). Jeder Monitor hat seine eigene DDC-Nummer und Überlagerung.
* **Entprellung und Sperre** — der Regler hat 180 ms Entprellung, alle `ddcutil`-Aufrufe teilen sich eine Sperre und werden bei belegtem Bus wiederholt (Konflikt mit PowerDevil).
* **Abdunkeln** — ein Wayland-Vollbildfenster mit `zwlr_layer_shell_v1` auf der Ebene `overlay`. `Qt.WindowTransparentForInput` ist aktiviert und die Eingaberegion bleibt leer, daher werden Klicks nicht abgefangen. Für Transparenz wird `QQuickWindow.setDefaultAlphaBuffer(True)` vor dem Erzeugen von Fenstern aufgerufen.
* **Infobereich** — ein StatusNotifierItem über `libayatana-appindicator`: Das eingebaute `QSystemTrayIcon` von Qt registriert sich unter Wayland in Plasma nicht.

## Einschränkungen

* Nur Wayland: KDE Plasma 6 oder GNOME.
* Unter GNOME benötigt die Helligkeit externer Monitore `ddcutil`. Ohne es funktioniert das Abdunkeln weiterhin.
* **Software-Kontrast kann auf manchen Monitoren Artefakte verursachen.** Bei LG und ähnlichen Panels kann eine Kontrastreduzierung über die ICC/VCGT-Kurve Streifen oder ein ausgewaschenes Bild erzeugen; 100 % ist dort der sichere Wert.
* Qualität und Verfügbarkeit von DDC/CI hängen von Monitor, Kabel und Anschluss ab.
* Der softwarebasierte Kontrast auf Notebooks ist eine ICC-Kurve: Er wirkt nur, solange KWin das Farbprofil anwendet, und ändert nicht die physische Hintergrundbeleuchtung des Panels. Bei HDR-Bildschirmen kann das Verhalten abweichen.
* Getestet auf Arch Linux / CachyOS mit KDE Plasma 6 und GNOME Wayland, auch mit zwei Monitoren. Andere Distributionen werden aus denselben Quellen gebaut, aber vom Autor nicht getestet — eine Person mit KI kann nicht jede Distribution physisch testen.

## Deinstallation

```bash
# aus dem Repository-Ordner — oder, falls er nicht mehr existiert:
./uninstall.sh
~/.local/share/brightness-plus/uninstall.sh

# Pakete:
sudo apt remove brightness-plus    # Debian / Ubuntu
sudo dnf remove brightness-plus    # Fedora
sudo pacman -R brightness-plus     # Arch Linux
```

## Lizenz

MIT — siehe [LICENSE](LICENSE).
