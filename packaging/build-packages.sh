#!/usr/bin/env bash
# Собирает .deb, .rpm, .pkg.tar.zst и переносимый tar.gz в dist/.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VERSION="${1:-$(sed -n 's/^__version__ = "\(.*\)"/\1/p' "$ROOT/brightness_plus.py")}"
RELEASE="1"
OUT="$ROOT/dist"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/brightness-plus-pack.XXXXXX")"
trap 'rm -rf "$WORK"' EXIT

if [ -z "$VERSION" ]; then
    echo "Не удалось определить версию" >&2
    exit 1
fi

rm -rf "$OUT"
mkdir -p "$OUT" "$WORK/src/brightness-plus-$VERSION"

# ---------- общий набор файлов ----------
SRC="$WORK/src/brightness-plus-$VERSION"
cp "$ROOT/brightness_plus.py" "$ROOT/i18n.py" "$ROOT/Main.qml" \
    "$ROOT/MainGnome.qml" "$ROOT/Overlay.qml" "$ROOT/OverlayGnome.qml" "$SRC/"
cp "$ROOT/share/brightness-plus.svg" "$SRC/brightness-plus.svg"
cp "$ROOT/install.sh" "$ROOT/uninstall.sh" "$ROOT/LICENSE" "$SRC/"
cp "$ROOT"/README*.md "$SRC/"
cp -a "$ROOT/share" "$ROOT/packaging" "$ROOT/docs" "$SRC/"
[ -f "$ROOT/PKGBUILD" ] && cp "$ROOT/PKGBUILD" "$SRC/"

stage() {
    local root="$1"
    install -Dm644 "$ROOT/brightness_plus.py" "$root/usr/share/brightness-plus/brightness_plus.py"
    install -Dm644 "$ROOT/i18n.py" "$root/usr/share/brightness-plus/i18n.py"
    install -Dm644 "$ROOT/Main.qml" "$root/usr/share/brightness-plus/Main.qml"
    install -Dm644 "$ROOT/MainGnome.qml" "$root/usr/share/brightness-plus/MainGnome.qml"
    install -Dm644 "$ROOT/Overlay.qml" "$root/usr/share/brightness-plus/Overlay.qml"
    install -Dm644 "$ROOT/OverlayGnome.qml" "$root/usr/share/brightness-plus/OverlayGnome.qml"
    install -Dm644 "$ROOT/share/brightness-plus.svg" \
        "$root/usr/share/brightness-plus/brightness-plus.svg"

    install -d "$root/usr/bin"
    cat > "$root/usr/bin/brightness-plus" <<'EOF'
#!/bin/sh
exec python3 /usr/share/brightness-plus/brightness_plus.py "$@"
EOF
    chmod 0755 "$root/usr/bin/brightness-plus"

    install -d "$root/usr/share/applications"
    sed "s|@BIN@|/usr/bin/brightness-plus|g" \
        "$ROOT/share/brightness-plus.desktop.in" \
        > "$root/usr/share/applications/brightness-plus.desktop"
    chmod 0644 "$root/usr/share/applications/brightness-plus.desktop"

    install -Dm644 "$ROOT/share/brightness-plus.svg" \
        "$root/usr/share/icons/hicolor/scalable/apps/brightness-plus.svg"
    install -Dm644 "$ROOT/LICENSE" "$root/usr/share/doc/brightness-plus/copyright"
    install -Dm644 "$ROOT/README.md" "$root/usr/share/doc/brightness-plus/README.md"
}

# ---------- .deb ----------
DEB="$WORK/deb"
stage "$DEB"
mkdir -p "$DEB/DEBIAN"
INSTALLED_SIZE="$(du -sk "$DEB" | cut -f1)"
cat > "$DEB/DEBIAN/control" <<EOF
Package: brightness-plus
Version: $VERSION
Section: utils
Priority: optional
Architecture: all
Maintainer: emflekw <282206632+emflekw@users.noreply.github.com>
Installed-Size: $INSTALLED_SIZE
Depends: python3, python3-pyside6.qml | python3-pyside6
Recommends: ddcutil, brightnessctl, qml6-module-qtquick-controls, qml6-module-qtquick-layouts, qml6-module-qtquick, qml6-module-qtquick-window, qml6-module-org-kde-layershell | layer-shell-qt, colord, libayatana-appindicator3-1 | libappindicator3-1, python3-gi, gir1.2-ayatanaappindicator3-0.1, libgtk-3-0
Description: Brightness+ — brightness, dimming and contrast for KDE Plasma and GNOME Wayland
 A tiny brightness utility: monitor brightness via DDC/CI, KWin, GNOME or
 the backlight, a click-through black overlay for dimming below the monitor
 minimum, and contrast control via DDC/CI VCP 12 or a software ICC curve
 (KWin or colord). Per-monitor settings, tray icon and autostart.
EOF
chmod 0644 "$DEB/DEBIAN/control"
(cd "$DEB" && find usr -type f -exec md5sum {} + > DEBIAN/md5sums)
chmod 0644 "$DEB/DEBIAN/md5sums"
(cd "$DEB" && tar --owner=0 --group=0 --numeric-owner -czf "$WORK/data.tar.gz" ./usr)
(cd "$DEB/DEBIAN" && tar --owner=0 --group=0 --numeric-owner -czf "$WORK/control.tar.gz" ./control ./md5sums)
printf '2.0\n' > "$WORK/debian-binary"
(cd "$WORK" && ar rc "$OUT/Brightness_${VERSION}_all.deb" \
    debian-binary control.tar.gz data.tar.gz)

# ---------- .rpm ----------
RPMTOP="$WORK/rpm"
mkdir -p "$RPMTOP"/{BUILD,BUILDROOT,RPMS,SOURCES,SPECS,SRPMS}
tar -C "$WORK/src" -czf "$RPMTOP/SOURCES/brightness-plus-$VERSION.tar.gz" \
    "brightness-plus-$VERSION"
sed "s/^Version:.*/Version:        $VERSION/; s/^Release:.*/Release:        $RELEASE%{?dist}/" \
    "$ROOT/packaging/rpm/brightness-plus.spec" > "$RPMTOP/SPECS/brightness-plus.spec"
rpmbuild -bb --quiet \
    --define "_topdir $RPMTOP" \
    "$RPMTOP/SPECS/brightness-plus.spec" >/dev/null
cp "$RPMTOP/RPMS/noarch/brightness-plus-$VERSION-$RELEASE"*.noarch.rpm \
    "$OUT/Brightness-${VERSION}-${RELEASE}.noarch.rpm"

# ---------- Arch Linux ----------
ARCH="$WORK/arch"
stage "$ARCH"
SIZE="$(du -sb "$ARCH/usr" | cut -f1)"
cat > "$ARCH/.PKGINFO" <<EOF
pkgname = brightness-plus
pkgbase = brightness-plus
pkgver = $VERSION-$RELEASE
pkgdesc = Brightness, dimming and contrast for KDE Plasma and GNOME Wayland
url = https://github.com/emflekw/brightness-plus
builddate = $(date +%s)
packager = emflekw <282206632+emflekw@users.noreply.github.com>
size = $SIZE
arch = any
license = MIT
depend = python
depend = pyside6
optdepend = ddcutil: DDC/CI brightness and contrast for external monitors
optdepend = brightnessctl: backlight control for laptops
optdepend = layer-shell-qt: KDE layer-shell dimming overlay
optdepend = colord: ICC contrast in GNOME
optdepend = libayatana-appindicator: tray icon
optdepend = python-gobject: tray icon
optdepend = gtk3: tray icon
EOF
chmod 0644 "$ARCH/.PKGINFO"
(cd "$ARCH" && bsdtar -czf .MTREE --format=mtree \
    --options='!all,use-set,type,uid,gid,mode,time,size,md5,sha256,link' \
    .PKGINFO usr)
(cd "$ARCH" && bsdtar --zstd --uid 0 --gid 0 -cf \
    "$OUT/brightness-plus-${VERSION}-${RELEASE}-any.pkg.tar.zst" \
    .PKGINFO .MTREE usr)

# ---------- переносимый архив ----------
tar -C "$WORK/src" -czf "$OUT/Brightness-${VERSION}.tar.gz" \
    "brightness-plus-$VERSION"

# ---------- контрольные суммы ----------
(cd "$OUT" && sha256sum Brightness_* Brightness-* brightness-plus-* > SHA256SUMS)

echo "Готово: $OUT"
ls -lh "$OUT"
