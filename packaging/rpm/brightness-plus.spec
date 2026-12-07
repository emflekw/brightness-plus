Name:           brightness-plus
Version:        1.2.3
Release:        1%{?dist}
Summary:        Brightness+ — brightness, dimming and contrast for KDE Plasma and GNOME Wayland
License:        MIT
URL:            https://github.com/emflekw/brightness-plus
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch

Requires:       python3
Requires:       python3-pyside6
Recommends:     ddcutil
Recommends:     brightnessctl
Recommends:     layer-shell-qt
Recommends:     colord
Recommends:     libayatana-appindicator-gtk3
Recommends:     python3-gobject
Recommends:     gtk3

%description
Brightness+ is a tiny brightness utility for KDE Plasma and GNOME on
Wayland: monitor brightness via DDC/CI, KWin, GNOME or the backlight, a
click-through black overlay for dimming below the monitor minimum, and
contrast control via DDC/CI VCP 12 or a software ICC curve (KWin or
colord). Per-monitor settings, a PowerDevil restart button on KDE,
autostart and a tray icon.

%prep
%setup -q

%build

%install
mkdir -p %{buildroot}%{_datadir}/brightness-plus
install -m 0644 brightness_plus.py %{buildroot}%{_datadir}/brightness-plus/brightness_plus.py
install -m 0644 i18n.py %{buildroot}%{_datadir}/brightness-plus/i18n.py
install -m 0644 Main.qml %{buildroot}%{_datadir}/brightness-plus/Main.qml
install -m 0644 MainGnome.qml %{buildroot}%{_datadir}/brightness-plus/MainGnome.qml
install -m 0644 Overlay.qml %{buildroot}%{_datadir}/brightness-plus/Overlay.qml
install -m 0644 OverlayGnome.qml %{buildroot}%{_datadir}/brightness-plus/OverlayGnome.qml
install -m 0644 share/brightness-plus.svg %{buildroot}%{_datadir}/brightness-plus/brightness-plus.svg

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
* Mon Dec 07 2026 emflekw <282206632+emflekw@users.noreply.github.com> - 1.2.3-1
- Fixed the GNOME selection menus: ComboBox delegates now show their
  labels, and the popup opens below the field instead of over it.

* Mon Dec 07 2026 emflekw <282206632+emflekw@users.noreply.github.com> - 1.2.2-1
- GNOME mode now uses its own compact Adwaita-style interface; the KDE
  look is unchanged.
- On GNOME Wayland the window requests the Adwaita title bar when the
  Qt decoration plugin is available.
- Window height follows the active tab and is capped to the screen.

* Sun Dec 06 2026 emflekw <282206632+emflekw@users.noreply.github.com> - 1.2.1-1
- GNOME dimming and contrast now go through a corrected VCGT curve in the
  colord ICC profile, so the LG monitor dims and contrast is visible.
- Settings tab: choose Auto / KDE Plasma / GNOME and switch the interface
  language (English, Russian, Ukrainian, German, French, Spanish,
  Portuguese, Chinese, Japanese, Korean and the joke "rofl" locale).
- Documented that software contrast may cause artifacts on some monitors.

* Sun Dec 06 2026 emflekw <282206632+emflekw@users.noreply.github.com> - 1.2.0-1
- GNOME Wayland support: monitor enumeration, built-in brightness via
  org.gnome.SettingsDaemon.Power, ICC contrast via colord and gamma-LUT
  dimming through a temporary colord profile.
- KDE support kept: layer-shell overlay, KWin brightness and PowerDevil.
- Main.qml no longer requires Kirigami, so the app starts on GNOME.
- Added "refresh" command and a monitor refresh button for GNOME.

* Sat Dec 05 2026 emflekw <282206632+emflekw@users.noreply.github.com> - 1.1.0-1
- Contrast control: DDC/CI VCP 12 for external monitors, temporary ICC curve
  for laptops and screens without DDC/CI.
- KWin and backlight fallbacks; active backend shown in the status bar.
- 180 ms debounce, serialized ddcutil calls with retries on a busy I2C bus.
- Removed the white boost overlay.

* Sat Dec 05 2026 emflekw <282206632+emflekw@users.noreply.github.com> - 1.0.0-1
- First release: per-monitor brightness, dimming, boost, tray, autostart.
