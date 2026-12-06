# Brightness+ (Яркость+)

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · **Français** · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> Fait pour le fun et vibe-codé avec **DeepSeek V4.1 Flash**. À ne pas prendre trop au sérieux 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

Un petit utilitaire de luminosité pour **KDE Plasma 6 / Wayland** avec trois modes :

* **luminosité du moniteur** — 0–100 % : DDC/CI pour les moniteurs externes, KWin ou le rétroéclairage (`/sys/class/backlight`, `brightnessctl`) pour les portables ;
* **assombrissement supplémentaire** — un calque noir de 0–90 % par-dessus toutes les fenêtres : on peut descendre **sous le minimum matériel** ;
* **contraste** — 0–100 % : DDC/CI (VCP 12) pour les moniteurs externes, courbe ICC logicielle via KWin pour les portables et les écrans sans DDC/CI.

Les réglages sont propres à chaque moniteur : choisissez-le dans la liste de la fenêtre.

Le calque est dessiné via `zwlr_layer_shell_v1` (`LayerOverlay`), il est totalement transparent à la souris et au clavier et s'affiche au-dessus des fenêtres normales et plein écran. KDE le dessine sans capturer les entrées, les clics passent à travers.

![Capture d'écran](docs/screenshot.png)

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

* KDE Plasma 6, session **Wayland** (le calque ne fonctionne pas sous X11) ;
* `ddcutil` — moniteurs externes via DDC/CI (facultatif : sans lui, KWin et le rétroéclairage sont utilisés) ;
* `brightnessctl` — facultatif, pour le rétroéclairage des portables ;
* `PySide6` (Qt 6 Quick) ;
* modules QML : `kirigami`, `layer-shell-qt`, `qqc2-desktop-style` ;
* pour l'icône de notification : `libayatana-appindicator`, `python-gobject`, `gtk3` (sans eux l'application fonctionne, mais sans icône).

Arch Linux :

```bash
sudo pacman -S --needed ddcutil pyside6 kirigami layer-shell-qt \
    qqc2-desktop-style libayatana-appindicator python-gobject gtk3
```

Debian / Ubuntu (pour une installation depuis les sources ; le `.deb` installe les dépendances automatiquement) :

```bash
sudo apt install ddcutil brightnessctl python3-pyside6.qml \
    qml6-module-org-kde-kirigami qml6-module-org-kde-layershell \
    qml6-module-qtquick-controls qml6-module-qtquick-layouts \
    libayatana-appindicator3-1 python3-gi gir1.2-ayatanaappindicator3-0.1
```

Fedora (le `.rpm` installe les dépendances automatiquement) :

```bash
sudo dnf install ddcutil brightnessctl python3-pyside6 kf6-kirigami \
    layer-shell-qt qqc2-desktop-style libayatana-appindicator-gtk3 \
    python3-gobject gtk3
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

* `Brightness_1.1.0_all.deb` — Debian/Ubuntu : `sudo apt install ./Brightness_1.1.0_all.deb`
* `Brightness-1.1.0-1.noarch.rpm` — Fedora/openSUSE : `sudo dnf install ./Brightness-1.1.0-1.noarch.rpm`
* `brightness-plus-1.1.0-1-any.pkg.tar.zst` — Arch Linux : `sudo pacman -U ./brightness-plus-1.1.0-1-any.pkg.tar.zst`
* `Brightness-1.1.0.tar.gz` — archive portable : `tar -xzf Brightness-1.1.0.tar.gz && cd brightness-plus-1.1.0 && ./install.sh`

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

* Uniquement Wayland et KDE Plasma 6 (utilise `org.kde.layershell`).
* La qualité et la disponibilité du DDC/CI dépendent du moniteur, du câble et du port.
* Le contraste logiciel sur portable est une courbe ICC : il n'agit que tant que KWin applique le profil de couleur et ne change pas le rétroéclairage physique de la dalle. Sur les écrans HDR, le comportement peut différer.
* Le mode multi-écrans n'a été testé que sur un seul écran : le deuxième moniteur est mort, donc le fonctionnement de deux écrans en même temps n'a pas pu être vérifié. Le code prend en charge plusieurs moniteurs, mais cela n'a pas été testé. Помянем.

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
