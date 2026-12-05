#!/usr/bin/env bash
# Удаление «Яркости+» из домашнего каталога пользователя.
set -euo pipefail

DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
PREFIX="$DATA/brightness-plus"
BIN="$HOME/.local/bin"
APPS="$DATA/applications"
ICONS="$DATA/icons/hicolor/scalable/apps"

if [ -x "$BIN/brightness-plus" ]; then
    "$BIN/brightness-plus" quit >/dev/null 2>&1 || true
fi

rm -rf "$PREFIX"
rm -f "$BIN/brightness-plus"
rm -f "$APPS/brightness-plus.desktop"
rm -f "$ICONS/brightness-plus.svg"

if command -v kbuildsycoca6 >/dev/null 2>&1; then
    kbuildsycoca6 >/dev/null 2>&1 || true
fi

echo "Удалено."
