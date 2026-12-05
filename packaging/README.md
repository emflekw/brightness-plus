# Сборка пакетов

```bash
./packaging/build-packages.sh            # версия берётся из brightness_plus.py
./packaging/build-packages.sh 1.1.0      # или указать вручную
```

Результат появится в `dist/`:

* `Brightness_<версия>_all.deb` — Debian/Ubuntu;
* `Brightness-<версия>-1.noarch.rpm` — Fedora/openSUSE;
* `brightness-plus-<версия>-1-any.pkg.tar.zst` — Arch Linux;
* `Brightness-<версия>.tar.gz` — переносимый архив;
* `SHA256SUMS` — контрольные суммы.

Для Arch также есть готовый `packaging/arch/PKGBUILD`:

```bash
cd packaging/arch
makepkg -si
```

Пакеты ставят файлы в `/usr/share/brightness-plus`, команду
`/usr/bin/brightness-plus`, пункт меню и иконку. Пользовательская установка
через `./install.sh` продолжает работать независимо.
