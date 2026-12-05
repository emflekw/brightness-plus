# Brightness+ (Яркость+)

[English](README.en.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Deutsch** · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.md) · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> Aus Spaß gebaut und mit **DeepSeek V4.1 Flash** vibe-coded. Bitte nicht zu ernst nehmen 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

Ein schlankes Helligkeitswerkzeug für **KDE Plasma 6 / Wayland** mit drei Modi:

* **Monitorhelligkeit** — direkt über DDC/CI, 0–100 % (derselbe Bereich wie der KDE-Regler, aber mit Schreibprüfung);
* **zusätzliches Abdunkeln** — eine schwarze 0–90-%-Überlagerung über allen Fenstern: **dunkler als das Hardware-Minimum**;
* **zusätzliche Aufhellung** — eine weiße 0–50-%-Überlagerung: **heller als das Hardware-Maximum** (auf Kosten eines etwas geringeren Kontrasts).

Die Einstellungen gelten pro Monitor: einfach im Fenster aus der Liste auswählen.

Die Überlagerung wird über `zwlr_layer_shell_v1` (`LayerOverlay`) gezeichnet, ist vollständig transparent für Maus und Tastatur und liegt über normalen sowie Vollbildfenstern. KDE zeichnet sie ohne Eingaben abzufangen, Klicks gehen durch.

![Screenshot](docs/screenshot.png)

## Funktionen

* Regler für Monitorhelligkeit, Abdunkeln und Aufhellen, «Zurücksetzen»-Button, DDC/CI-Status.
* Mehrere Monitore: jeder hat eigene Helligkeit, Abdunkelung und Aufhellung; Monitor im Fenster auswählen.
* «PowerDevil neu starten» — wenn die Helligkeit «hängt» oder KDE sie zurücksetzt.
* Symbol im Infobereich: «Öffnen», «Zurücksetzen», «Beenden», aktuelle Werte im Titel.
* Beim Schließen wird das Fenster in den Infobereich ausgeblendet, die App läuft weiter.
* Einzelinstanz: ein erneuter Start schickt den Befehl an den laufenden Prozess.
* Kontrollkästchen «Beim Anmelden automatisch starten» — startet die App minimiert im Infobereich. Das Fenster hat eine feste Größe und lässt sich nicht maximieren.
* CLI-Befehle — praktisch für globale Tastenkürzel.
* Kein Root, keine KDE-Patches, keine Hintergrundeffekte des Compositors. Im Leerlauf 0 % CPU.

## Voraussetzungen

* KDE Plasma 6, **Wayland**-Sitzung (unter X11 funktioniert die Überlagerung nicht);
* `ddcutil` — Zugriff auf die Monitorhelligkeit;
* `PySide6` (Qt 6 Quick);
* QML-Module: `kirigami`, `layer-shell-qt`, `qqc2-desktop-style`;
* für das Infobereichssymbol: `libayatana-appindicator`, `python-gobject`, `gtk3` (ohne sie läuft die App, nur ohne Symbol).

Arch Linux:

```bash
sudo pacman -S --needed ddcutil pyside6 kirigami layer-shell-qt \
    qqc2-desktop-style libayatana-appindicator python-gobject gtk3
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

* `Brightness_1.0.0_all.deb` — Debian/Ubuntu: `sudo apt install ./Brightness_1.0.0_all.deb`
* `Brightness-1.0.0-1.noarch.rpm` — Fedora/openSUSE: `sudo dnf install ./Brightness-1.0.0-1.noarch.rpm`
* `brightness-plus-1.0.0-1-any.pkg.tar.zst` — Arch Linux: `sudo pacman -U ./brightness-plus-1.0.0-1-any.pkg.tar.zst`
* `Brightness-1.0.0.tar.gz` — portables Archiv: `tar -xzf Brightness-1.0.0.tar.gz && cd brightness-plus-1.0.0 && ./install.sh`

Prüfsummen stehen in `SHA256SUMS`.

## Benutzung

«Яркость+» im Anwendungsmenü öffnen oder starten:

```bash
brightness-plus
```

* **Monitor** — Monitor aus der Liste wählen; jeder behält eigene Helligkeit, Abdunkelung und Aufhellung.
* **Monitorhelligkeit** — Hardware-Helligkeit über DDC/CI.
* **Zusätzliches Abdunkeln** — schwarze Überlagerung; dunkler, als der KDE-Regler erlaubt.
* **Zusätzliche Aufhellung** — weiße Überlagerung; heller als das Hardware-Maximum. Abdunkeln und Aufhellen schließen sich gegenseitig aus.
* **Zurücksetzen** — alle Monitore: 100 %, Abdunkeln und Aufhellen 0 %.
* **PowerDevil neu starten** — `systemctl --user restart plasma-powerdevil.service`.

Abdunkelungs-/Aufhellungswerte werden nicht gespeichert — nach dem Beenden ist der Bildschirm wieder normal.

### Tastenkürzel

«Systemeinstellungen → Kurzbefehle → Befehl»:

```bash
brightness-plus up 10      # 10 % heller
brightness-plus down 10    # 10 % dunkler
brightness-plus set 70     # Monitorhelligkeit 70 %
brightness-plus dim 40     # Abdunkeln 40 %
brightness-plus boost 25   # Aufhellen 25 %
brightness-plus monitor 2  # Monitor wählen (1..N)
brightness-plus reset      # alles auf Standard
brightness-plus powerdevil # PowerDevil neu starten
brightness-plus show       # Fenster öffnen
brightness-plus quit       # beenden
```

## Wie es funktioniert

* **Monitorhelligkeit** wird mit `ddcutil --display N setvcp 10 V` geschrieben und per `getvcp 10` geprüft; bei einem Fehler wird es erneut versucht, danach erfolgt der Rückfall auf `kscreen-doctor`.
* **Monitore** werden so zugeordnet: KWin-Ausgänge (`kscreen-doctor -j`) werden über den DRM-Connector mit DDC-Displays verknüpft (`card1-HDMI-A-1` → `HDMI-A-1`). Jeder Monitor hat seine eigene DDC-Nummer und Überlagerung.
* **Abdunkeln/Aufhellen** — ein Wayland-Vollbildfenster mit `zwlr_layer_shell_v1` auf der Ebene `overlay`. `Qt.WindowTransparentForInput` ist aktiviert und die Eingaberegion bleibt leer, daher werden Klicks nicht abgefangen. Für Transparenz wird `QQuickWindow.setDefaultAlphaBuffer(True)` vor dem Erzeugen von Fenstern aufgerufen.
* **Infobereich** — ein StatusNotifierItem über `libayatana-appindicator`: Das eingebaute `QSystemTrayIcon` von Qt registriert sich unter Wayland in Plasma nicht.

## Einschränkungen

* Nur Wayland und KDE Plasma 6 (verwendet `org.kde.layershell`).
* Qualität und Verfügbarkeit von DDC/CI hängen von Monitor, Kabel und Anschluss ab.
* Die softwarebasierte Aufhellung hebt den Schwarzwert an, daher sinkt der Kontrast etwas — eine physikalische Grenze dieses Ansatzes.
* Der Mehrmonitor-Modus wurde nur auf einem Bildschirm getestet: Der zweite Monitor ist gestorben, daher konnte der Betrieb mit zwei Bildschirmen gleichzeitig nicht geprüft werden. Der Code unterstützt mehrere Monitore, wurde aber nicht getestet. Помянем.

## Deinstallation

```bash
./uninstall.sh
```

## Lizenz

MIT — siehe [LICENSE](LICENSE).
