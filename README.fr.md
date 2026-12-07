# Brightness+ (Яркость+)

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · **Français** · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> Fait pour le fun et vibe-codé avec **DeepSeek V4.1 Flash**. À ne pas prendre trop au sérieux 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

Un petit utilitaire de luminosité pour **KDE Plasma 6 & GNOME / Wayland** avec trois modes :

* **luminosité du moniteur** — 0–100 % : DDC/CI pour les moniteurs externes, KWin ou le rétroéclairage (`/sys/class/backlight`, `brightnessctl`) pour les portables ;
* **assombrissement supplémentaire** — un calque noir de 0–90 % par-dessus toutes les fenêtres : on peut descendre **sous le minimum matériel** ;
* **contraste** — 0–100 % : DDC/CI (VCP 12) pour les moniteurs externes, courbe ICC logicielle via KWin pour les portables et les écrans sans DDC/CI.

Les réglages sont propres à chaque moniteur : choisissez-le dans la liste de la fenêtre.

Le calque est dessiné via `zwlr_layer_shell_v1` (`LayerOverlay`), il est totalement transparent à la souris et au clavier et s'affiche au-dessus des fenêtres normales et plein écran. KDE le dessine sans capturer les entrées, les clics passent à travers.

![Capture d'écran](docs/screenshot.png)

![Mode GNOME](docs/screenshot-gnome.png)

## Fonctionnalités

* Curseurs de luminosité du moniteur, de contraste et d'assombrissement, bouton « Réinitialiser », indicateur du backend actif (DDC/CI, KWin ou Backlight).
* Plusieurs moniteurs : chacun a sa propre luminosité, son contraste et son assombrissement ; choix du moniteur dans la fenêtre.
* Bouton « Redémarrer PowerDevil » — si la luminosité « se bloque » ou si KDE la réinitialise.
* Icône dans la zone de notification : « Ouvrir », « Réinitialiser », « Quitter », valeurs actuelles dans le titre.
* Fermer la fenêtre la masque dans la zone de notification, l'application continue de tourner.
* Instance unique : un nouveau lancement envoie la commande au processus déjà actif.
* Case « Lancer automatiquement à la connexion » — démarre l'application réduite dans la zone de notification. La fenêtre a une taille fixe et ne peut pas être agrandie.
* Commandes CLI — pratiques pour des raccourcis clavier globaux.
* Sans root, sans patch de KDE et sans effets d'arrière-plan du compositeur. Au repos : 0 % de CPU.

## Prérequis

* KDE Plasma 6 ou GNOME, session **Wayland** (le calque ne fonctionne pas sous X11) ;
* `ddcutil` — moniteurs externes via DDC/CI (obligatoire sous GNOME ; sous KDE, sans lui, KWin et le rétroéclairage sont utilisés) ;
* `brightnessctl` — facultatif, pour le rétroéclairage des portables ;
* `PySide6` (Qt 6 Quick) ;
* `colord` — contraste ICC sous GNOME ;
* modules QML : `layer-shell-qt` (KDE, facultatif), `qqc2-desktop-style` (KDE, facultatif) ;
* pour l'icône de notification : `libayatana-appindicator`, `python-gobject`, `gtk3` (sans eux l'application fonctionne, mais sans icône).

Arch Linux :

```bash
sudo pacman -S --needed ddcutil pyside6 colord \
    libayatana-appindicator python-gobject gtk3
# optional on KDE:
sudo pacman -S --needed layer-shell-qt qqc2-desktop-style
```

Debian / Ubuntu (pour une installation depuis les sources ; le `.deb` installe les dépendances automatiquement) :

```bash
sudo apt install ddcutil brightnessctl python3-pyside6.qml colord \
    qml6-module-qtquick-controls qml6-module-qtquick-layouts \
    libayatana-appindicator3-1 python3-gi gir1.2-ayatanaappindicator3-0.1
# optional on KDE:
sudo apt install qml6-module-org-kde-layershell
```

Fedora (le `.rpm` installe les dépendances automatiquement) :

```bash
sudo dnf install ddcutil brightnessctl python3-pyside6 colord \
    libayatana-appindicator-gtk3 python3-gobject gtk3
# optional on KDE:
sudo dnf install layer-shell-qt qqc2-desktop-style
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

* `Brightness_1.2.2_all.deb` — Debian/Ubuntu : `sudo apt install ./Brightness_1.2.2_all.deb`
* `Brightness-1.2.2-1.noarch.rpm` — Fedora/openSUSE : `sudo dnf install ./Brightness-1.2.2-1.noarch.rpm`
* `brightness-plus-1.2.2-1-any.pkg.tar.zst` — Arch Linux : `sudo pacman -U ./brightness-plus-1.2.2-1-any.pkg.tar.zst`
* `Brightness-1.2.2.tar.gz` — archive portable : `tar -xzf Brightness-1.2.2.tar.gz && cd brightness-plus-1.2.2 && ./install.sh`

Les sommes de contrôle sont dans `SHA256SUMS`.

## Utilisation

Ouvrez « Яркость+ » depuis le menu des applications ou lancez :

```bash
brightness-plus
```

* **Moniteur** — choisissez un moniteur dans la liste ; chacun conserve sa luminosité, son contraste et son assombrissement.
* **Luminosité du moniteur** — DDC/CI pour un moniteur externe, KWin ou rétroéclairage pour un portable.
* **Contraste** — DDC/CI (VCP 12) pour un moniteur externe, courbe ICC logicielle pour un portable. Au démarrage, le contraste actuel est lu et mémorisé comme valeur par défaut.
* **Assombrissement supplémentaire** — calque noir ; plus sombre que ne le permet le curseur KDE. Aucun conflit avec le contraste.
* **Réinitialiser** — tous les moniteurs : luminosité 100 %, assombrissement 0 %, contraste revenu à la valeur lue au démarrage.
* **Redémarrer PowerDevil** — `systemctl --user restart plasma-powerdevil.service`.

Les valeurs d'assombrissement ne sont pas conservées entre les lancements — après avoir quitté, l'écran redevient normal. Le contraste d'un moniteur externe reste dans le moniteur ; le profil ICC est supprimé à la fermeture.

### Raccourcis clavier

« Configuration système → Raccourcis → Commande » :

```bash
brightness-plus up 10      # +10 % de luminosité
brightness-plus down 10    # -10 % de luminosité
brightness-plus set 70     # luminosité du moniteur 70 %
brightness-plus dim 40     # assombrissement 40 %
brightness-plus contrast 70 # contraste 70 %
brightness-plus monitor 2  # choisir le moniteur (1..N)
brightness-plus reset      # tout par défaut
brightness-plus powerdevil # redémarrer PowerDevil
brightness-plus show       # ouvrir la fenêtre
brightness-plus quit       # quitter
```

## Comment ça marche

* **La luminosité** est écrite avec `ddcutil --display N setvcp 10 V` et vérifiée en lisant `getvcp 10` ; si le bus est occupé, jusqu'à trois tentatives. Si une sortie n'est pas dans `ddcutil` (portable, écran sans DDC/CI), l'I2C n'est pas touché : on utilise `kscreenctl`/`kscreen-doctor`, puis `/sys/class/backlight` ou `brightnessctl`.
* **Le contraste** est écrit dans VCP 12 pour les moniteurs DDC/CI, avec vérification par lecture. Pour les portables et les écrans sans DDC/CI, un profil ICC temporaire avec la courbe de contraste est créé et appliqué via `kscreenctl … set-icc-profile` (équivalent de `kscreen-doctor output.<NAME>.iccProfilePath`) ; le profil d'origine est restauré à la fermeture.
* **Les moniteurs** sont associés ainsi : les sorties KWin (`kscreenctl list-outputs --json`) sont reliées aux écrans DDC par le connecteur DRM (`card1-HDMI-A-1` → `HDMI-A-1`). Chaque moniteur a son propre numéro DDC et son propre calque.
* **Anti-rebond et verrou** — le curseur a un anti-rebond de 180 ms, tous les appels `ddcutil` partagent un verrou et sont réessayés quand le bus est occupé (conflit avec PowerDevil).
* **Assombrissement** — une fenêtre Wayland plein écran avec `zwlr_layer_shell_v1` sur la couche `overlay`. `Qt.WindowTransparentForInput` est activé et la région d'entrée reste vide, donc le calque n'intercepte pas les clics. Pour la semi-transparence, `QQuickWindow.setDefaultAlphaBuffer(True)` est appelé avant la création des fenêtres.
* **Zone de notification** — un StatusNotifierItem via `libayatana-appindicator` : le `QSystemTrayIcon` intégré de Qt ne s'enregistre pas sous Wayland dans Plasma.

## Limitations

* Uniquement Wayland : KDE Plasma 6 ou GNOME.
* Sous GNOME, la luminosité des moniteurs externes nécessite `ddcutil`. Sans lui, l'assombrissement fonctionne toujours.
* **Le contraste logiciel peut créer des artefacts sur certains moniteurs.** Sur les dalles LG et similaires, réduire le contraste via la courbe ICC/VCGT peut produire des bandes ou une image délavée ; 100 % est la valeur sûre.
* La qualité et la disponibilité du DDC/CI dépendent du moniteur, du câble et du port.
* Le contraste logiciel sur portable est une courbe ICC : il n'agit que tant que KWin applique le profil de couleur et ne change pas le rétroéclairage physique de la dalle. Sur les écrans HDR, le comportement peut différer.
* Testé sur Arch Linux / CachyOS avec KDE Plasma 6 et GNOME Wayland, y compris avec deux moniteurs. Les autres distributions sont construites à partir des mêmes sources mais ne sont pas testées par l'auteur — une seule personne avec une IA ne peut pas tester physiquement toutes les distributions.

## Désinstallation

```bash
# depuis le dossier du dépôt — ou, s'il a été supprimé :
./uninstall.sh
~/.local/share/brightness-plus/uninstall.sh

# paquets :
sudo apt remove brightness-plus    # Debian / Ubuntu
sudo dnf remove brightness-plus    # Fedora
sudo pacman -R brightness-plus     # Arch Linux
```

## Licence

MIT — voir [LICENSE](LICENSE).
