#!/usr/bin/env bash
# Установка «Яркости+» в домашний каталог пользователя.
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
PREFIX="$DATA/brightness-plus"
BIN="$HOME/.local/bin"
APPS="$DATA/applications"
ICONS="$DATA/icons/hicolor/scalable/apps"

mkdir -p "$PREFIX" "$BIN" "$APPS" "$ICONS"

install -m 0644 "$SRC/brightness_plus.py" "$PREFIX/brightness_plus.py"
install -m 0644 "$SRC/i18n.py" "$PREFIX/i18n.py"
install -m 0644 "$SRC/Main.qml" "$PREFIX/Main.qml"
install -m 0644 "$SRC/MainGnome.qml" "$PREFIX/MainGnome.qml"
install -m 0644 "$SRC/Overlay.qml" "$PREFIX/Overlay.qml"
install -m 0644 "$SRC/OverlayGnome.qml" "$PREFIX/OverlayGnome.qml"
install -m 0644 "$SRC/share/brightness-plus.svg" "$PREFIX/brightness-plus.svg"
install -m 0755 "$SRC/uninstall.sh" "$PREFIX/uninstall.sh"
install -m 0644 "$SRC/share/brightness-plus.svg" "$ICONS/brightness-plus.svg"

cat > "$BIN/brightness-plus" <<EOF
#!/bin/sh
exec /usr/bin/python3 "$PREFIX/brightness_plus.py" "\$@"
EOF
chmod 0755 "$BIN/brightness-plus"

sed "s|@BIN@|$BIN/brightness-plus|g" \
    "$SRC/share/brightness-plus.desktop.in" > "$APPS/brightness-plus.desktop"

if command -v desktop-file-validate >/dev/null 2>&1; then
    desktop-file-validate "$APPS/brightness-plus.desktop" || true
fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -q -t -f "$DATA/icons/hicolor" 2>/dev/null || true
fi
if command -v kbuildsycoca6 >/dev/null 2>&1; then
    kbuildsycoca6 >/dev/null 2>&1 || true
fi

echo "Готово."
echo "  файлы:  $PREFIX"
echo "  запуск: $BIN/brightness-plus"
echo "  меню:   «Яркость+»"
echo
echo "Если приложение уже было запущено — перезапустите его,"
echo "чтобы загрузилась новая версия:"
echo "  $BIN/brightness-plus quit && $BIN/brightness-plus"
