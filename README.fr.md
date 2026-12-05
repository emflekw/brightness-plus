# Brightness+ (Яркость+)

[English](README.en.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · **Français** · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.md) · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> Fait pour le fun et vibe-codé avec **DeepSeek V4.1 Flash**. À ne pas prendre trop au sérieux 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

Un petit utilitaire de luminosité pour **KDE Plasma 6 / Wayland** avec trois modes :

* **luminosité du moniteur** — directement via DDC/CI, 0–100 % (la même plage que le curseur KDE, mais avec vérification de l'écriture) ;
* **assombrissement supplémentaire** — un calque noir de 0–90 % par-dessus toutes les fenêtres : on peut descendre **sous le minimum matériel** ;
* **éclaircissement supplémentaire** — un calque blanc de 0–50 % : on peut monter **au-dessus du maximum matériel** (au prix d'un contraste légèrement réduit).

Les réglages sont propres à chaque moniteur : choisissez-le dans la liste de la fenêtre.

Le calque est dessiné via `zwlr_layer_shell_v1` (`LayerOverlay`), il est totalement transparent à la souris et au clavier et s'affiche au-dessus des fenêtres normales et plein écran. KDE le dessine sans capturer les entrées, les clics passent à travers.

![Capture d'écran](docs/screenshot.png)

## Fonctionnalités

* Curseurs de luminosité du moniteur, d'assombrissement et d'éclaircissement, bouton « Réinitialiser », état DDC/CI.
* Plusieurs moniteurs : chacun a sa propre luminosité, son assombrissement et son éclaircissement ; choix du moniteur dans la fenêtre.
* Bouton « Redémarrer PowerDevil » — si la luminosité « se bloque » ou si KDE la réinitialise.
* Icône dans la zone de notification : « Ouvrir », « Réinitialiser », « Quitter », valeurs actuelles dans le titre.
* Fermer la fenêtre la masque dans la zone de notification, l'application continue de tourner.
* Instance unique : un nouveau lancement envoie la commande au processus déjà actif.
* Case « Lancer automatiquement à la connexion » — démarre l'application réduite dans la zone de notification. La fenêtre a une taille fixe et ne peut pas être agrandie.
* Commandes CLI — pratiques pour des raccourcis clavier globaux.
* Sans root, sans patch de KDE et sans effets d'arrière-plan du compositeur. Au repos : 0 % de CPU.

## Prérequis

* KDE Plasma 6, session **Wayland** (le calque ne fonctionne pas sous X11) ;
* `ddcutil` — accès à la luminosité du moniteur ;
* `PySide6` (Qt 6 Quick) ;
* modules QML : `kirigami`, `layer-shell-qt`, `qqc2-desktop-style` ;
* pour l'icône de notification : `libayatana-appindicator`, `python-gobject`, `gtk3` (sans eux l'application fonctionne, mais sans icône).

Arch Linux :

```bash
sudo pacman -S --needed ddcutil pyside6 kirigami layer-shell-qt \
    qqc2-desktop-style libayatana-appindicator python-gobject gtk3
```

Vérifiez que le moniteur répond en DDC/CI :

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

Le script installe les fichiers dans `~/.local/share/brightness-plus`, crée la
commande `~/.local/bin/brightness-plus` et ajoute une entrée « Яркость+ » au
menu des applications. Assurez-vous que `~/.local/bin` est dans le `PATH`.

## Paquets prêts à l'emploi

Des paquets précompilés sont disponibles dans les [releases](https://github.com/emflekw/brightness-plus/releases) :

* `Brightness_1.0.0_all.deb` — Debian/Ubuntu : `sudo apt install ./Brightness_1.0.0_all.deb`
* `Brightness-1.0.0-1.noarch.rpm` — Fedora/openSUSE : `sudo dnf install ./Brightness-1.0.0-1.noarch.rpm`
* `brightness-plus-1.0.0-1-any.pkg.tar.zst` — Arch Linux : `sudo pacman -U ./brightness-plus-1.0.0-1-any.pkg.tar.zst`
* `Brightness-1.0.0.tar.gz` — archive portable : `tar -xzf Brightness-1.0.0.tar.gz && cd brightness-plus-1.0.0 && ./install.sh`

Les sommes de contrôle sont dans `SHA256SUMS`.

## Utilisation

Ouvrez « Яркость+ » depuis le menu des applications ou lancez :

```bash
brightness-plus
```

* **Moniteur** — choisissez un moniteur dans la liste ; chacun conserve sa luminosité, son assombrissement et son éclaircissement.
* **Luminosité du moniteur** — luminosité matérielle via DDC/CI.
* **Assombrissement supplémentaire** — calque noir ; plus sombre que ne le permet le curseur KDE.
* **Éclaircissement supplémentaire** — calque blanc ; plus lumineux que le maximum matériel. Assombrissement et éclaircissement s'excluent.
* **Réinitialiser** — tous les moniteurs : 100 %, assombrissement et éclaircissement à 0 %.
* **Redémarrer PowerDevil** — `systemctl --user restart plasma-powerdevil.service`.

Les valeurs d'assombrissement/éclaircissement ne sont pas conservées entre les lancements — après avoir quitté, l'écran redevient normal.

### Raccourcis clavier

« Configuration système → Raccourcis → Commande » :

```bash
brightness-plus up 10      # +10 % de luminosité
brightness-plus down 10    # -10 % de luminosité
brightness-plus set 70     # luminosité du moniteur 70 %
brightness-plus dim 40     # assombrissement 40 %
brightness-plus boost 25   # éclaircissement 25 %
brightness-plus monitor 2  # choisir le moniteur (1..N)
brightness-plus reset      # tout par défaut
brightness-plus powerdevil # redémarrer PowerDevil
brightness-plus show       # ouvrir la fenêtre
brightness-plus quit       # quitter
```

## Comment ça marche

* **La luminosité du moniteur** est écrite avec `ddcutil --display N setvcp 10 V` et vérifiée en lisant `getvcp 10` ; en cas d'échec, une nouvelle tentative, puis un repli sur `kscreen-doctor`.
* **Les moniteurs** sont associés ainsi : les sorties KWin (`kscreen-doctor -j`) sont reliées aux écrans DDC par le connecteur DRM (`card1-HDMI-A-1` → `HDMI-A-1`). Chaque moniteur a son propre numéro DDC et son propre calque.
* **Assombrissement/éclaircissement** — une fenêtre Wayland plein écran avec `zwlr_layer_shell_v1` sur la couche `overlay`. `Qt.WindowTransparentForInput` est activé et la région d'entrée reste vide, donc le calque n'intercepte pas les clics. Pour la semi-transparence, `QQuickWindow.setDefaultAlphaBuffer(True)` est appelé avant la création des fenêtres.
* **Zone de notification** — un StatusNotifierItem via `libayatana-appindicator` : le `QSystemTrayIcon` intégré de Qt ne s'enregistre pas sous Wayland dans Plasma.

## Limitations

* Uniquement Wayland et KDE Plasma 6 (utilise `org.kde.layershell`).
* La qualité et la disponibilité du DDC/CI dépendent du moniteur, du câble et du port.
* L'éclaircissement logiciel relève le niveau de noir, le contraste baisse donc légèrement — c'est une limite physique de cette approche.
* Le mode multi-écrans n'a été testé que sur un seul écran : le deuxième moniteur est mort, donc le fonctionnement de deux écrans en même temps n'a pas pu être vérifié. Le code prend en charge plusieurs moniteurs, mais cela n'a pas été testé. Помянем.

## Désinstallation

```bash
./uninstall.sh
```

## Licence

MIT — voir [LICENSE](LICENSE).
