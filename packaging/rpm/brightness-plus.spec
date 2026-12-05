Name:           brightness-plus
Version:        1.1.0
Release:        1%{?dist}
Summary:        Brightness+ — brightness, dimming and contrast for KDE Plasma 6 / Wayland
License:        MIT
URL:            https://github.com/emflekw/brightness-plus
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch

Requires:       python3
Recommends:     ddcutil
Recommends:     brightnessctl
Requires:       python3-pyside6
Recommends:     kf6-kirigami
Recommends:     layer-shell-qt
Recommends:     qqc2-desktop-style
Recommends:     libayatana-appindicator-gtk3
Recommends:     python3-gobject
Recommends:     gtk3

%description
Brightness+ is a tiny brightness utility for KDE Plasma 6 on Wayland:
monitor brightness via DDC/CI, KWin or the backlight, a click-through black
overlay for dimming below the monitor minimum, and contrast control via
DDC/CI VCP 12 or a software ICC curve. Per-monitor settings, a PowerDevil
restart button, autostart and a tray icon.

%prep
%setup -q

%build

%install
mkdir -p %{buildroot}%{_datadir}/brightness-plus
install -m 0644 brightness_plus.py %{buildroot}%{_datadir}/brightness-plus/brightness_plus.py
install -m 0644 Main.qml %{buildroot}%{_datadir}/brightness-plus/Main.qml
install -m 0644 Overlay.qml %{buildroot}%{_datadir}/brightness-plus/Overlay.qml

install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/brightness-plus <<'EOF'
#!/bin/sh
exec python3 /usr/share/brightness-plus/brightness_plus.py "$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/brightness-plus

install -d %{buildroot}%{_datadir}/applications
sed 's|@BIN@|%{_bindir}/brightness-plus|g' \
    share/brightness-plus.desktop.in \
    > %{buildroot}%{_datadir}/applications/brightness-plus.desktop

install -Dm644 share/brightness-plus.svg \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/brightness-plus.svg

%post
update-desktop-database -q %{_datadir}/applications 2>/dev/null || :
gtk-update-icon-cache -q -t -f %{_datadir}/icons/hicolor 2>/dev/null || :

%postun
update-desktop-database -q %{_datadir}/applications 2>/dev/null || :
gtk-update-icon-cache -q -t -f %{_datadir}/icons/hicolor 2>/dev/null || :

%files
%license LICENSE
%doc README.md
%{_bindir}/brightness-plus
%{_datadir}/brightness-plus/
%{_datadir}/applications/brightness-plus.desktop
%{_datadir}/icons/hicolor/scalable/apps/brightness-plus.svg

%changelog
* Sat Dec 05 2026 emflekw <282206632+emflekw@users.noreply.github.com> - 1.1.0-1
- Contrast control: DDC/CI VCP 12 for external monitors, temporary ICC curve
  for laptops and screens without DDC/CI.
- KWin and backlight fallbacks; active backend shown in the status bar.
- 180 ms debounce, serialized ddcutil calls with retries on a busy I2C bus.
- Removed the white boost overlay.

* Sat Dec 05 2026 emflekw <282206632+emflekw@users.noreply.github.com> - 1.0.0-1
- First release: per-monitor brightness, dimming, boost, tray, autostart.
