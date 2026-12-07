# Brightness+ (Яркость+)

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · **한국어** · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> 재미로 만들었고 **DeepSeek V4.1 Flash**로 바이브 코딩했습니다. 너무 진지하게 받아들이지 마세요 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

**KDE Plasma 6 & GNOME / Wayland**용 가벼운 밝기 유틸리티로, 세 가지 모드가 있습니다:

* **모니터 밝기** — 0–100 %: 외부 모니터는 DDC/CI, 노트북은 KWin 또는 백라이트(`/sys/class/backlight`, `brightnessctl`) 사용;
* **추가 어둡게** — 모든 창 위에 0–90 % 검은 오버레이: 하드웨어 최소 밝기보다 **더 어둡게** 만들 수 있습니다;
* **대비** — 0–100 %: 외부 모니터는 DDC/CI(VCP 12), 노트북과 DDC/CI가 없는 화면은 KWin 소프트웨어 ICC 곡선.

설정은 모니터별로 따로 저장됩니다. 창의 목록에서 모니터를 선택하세요.

오버레이는 `zwlr_layer_shell_v1`(`LayerOverlay`)로 그려지며, 마우스와 키보드 입력을 완전히 통과하고 일반 창과 전체 화면 창 위에 표시됩니다. KDE는 입력을 가로채지 않고 그리므로 클릭이 그대로 전달됩니다.

![스크린샷](docs/screenshot.png)

![GNOME 모드](docs/screenshot-gnome.png)

## 기능

* 모니터 밝기·대비·어둡게 슬라이더, «초기화» 버튼, 현재 백엔드 표시(DDC/CI, KWin, Backlight).
* 여러 모니터: 각 모니터마다 밝기·대비·어둡게 설정이 따로 있습니다. 창에서 모니터를 선택하세요.
* «PowerDevil 다시 시작» 버튼 — 밝기가 «멈췄거나» KDE가 초기화했을 때 사용합니다.
* 시스템 트레이 아이콘: «열기», «초기화», «종료», 제목에 현재 값 표시.
* 창을 닫으면 트레이로 숨겨지고 앱은 계속 실행됩니다.
* 단일 인스턴스: 다시 실행하면 이미 실행 중인 프로세스에 명령을 전달합니다.
* «로그인 시 자동 시작» 체크박스 — 트레이로 최소화된 상태로 시작합니다. 창 크기는 고정되어 전체 화면으로 만들 수 없습니다.
* CLI 명령 — 전역 단축키에 연결하기 편리합니다.
* root 불필요, KDE 수정 불필요, 컴포지터 백그라운드 효과 없음. 유휴 시 CPU 0 %.

## 요구 사항

* KDE Plasma 6 또는 GNOME, **Wayland** 세션 (X11에서는 오버레이가 동작하지 않습니다);
* `ddcutil` — 외부 모니터를 DDC/CI로 제어(GNOME에서는 필수, KDE에서는 없으면 KWin과 백라이트 사용);
* `brightnessctl` — 선택 사항, 노트북 백라이트용;
* `PySide6` (Qt 6 Quick);
* `colord` — GNOME의 ICC 대비용;
* QML 모듈: `layer-shell-qt`(KDE, 선택), `qqc2-desktop-style`(KDE, 선택);
* 트레이 아이콘: `libayatana-appindicator`, `python-gobject`, `gtk3` (없어도 앱은 동작하지만 트레이 아이콘이 없습니다).

Arch Linux:

```bash
sudo pacman -S --needed ddcutil pyside6 colord \
    libayatana-appindicator python-gobject gtk3
# optional on KDE:
sudo pacman -S --needed layer-shell-qt qqc2-desktop-style
```

Debian / Ubuntu(소스에서 설치하는 경우. `.deb`는 의존성을 자동으로 설치합니다):

```bash
sudo apt install ddcutil brightnessctl python3-pyside6.qml colord \
    qml6-module-qtquick-controls qml6-module-qtquick-layouts \
    libayatana-appindicator3-1 python3-gi gir1.2-ayatanaappindicator3-0.1
# optional on KDE:
sudo apt install qml6-module-org-kde-layershell
```

Fedora(`.rpm`은 의존성을 자동으로 설치합니다):

```bash
sudo dnf install ddcutil brightnessctl python3-pyside6 colord \
    libayatana-appindicator-gtk3 python3-gobject gtk3
# optional on KDE:
sudo dnf install layer-shell-qt qqc2-desktop-style
```

모니터가 DDC/CI에 응답하는지 확인하세요:

```bash
ddcutil detect
ddcutil getvcp 10
```

## 설치

```bash
git clone https://github.com/emflekw/brightness-plus.git
cd brightness-plus
./install.sh
```

스크립트는 파일을 `~/.local/share/brightness-plus`에 설치하고,
`~/.local/bin/brightness-plus` 명령을 만들며, 애플리케이션 메뉴에
«Яркость+» 항목을 추가합니다. `~/.local/bin`이 `PATH`에 있는지 확인하세요.

## 배포 패키지

[릴리스](https://github.com/emflekw/brightness-plus/releases)에 미리 빌드된 패키지가 있습니다:

* `Brightness_1.2.3_all.deb` — Debian/Ubuntu: `sudo apt install ./Brightness_1.2.3_all.deb`
* `Brightness-1.2.3-1.noarch.rpm` — Fedora/openSUSE: `sudo dnf install ./Brightness-1.2.3-1.noarch.rpm`
* `brightness-plus-1.2.3-1-any.pkg.tar.zst` — Arch Linux: `sudo pacman -U ./brightness-plus-1.2.3-1-any.pkg.tar.zst`
* `Brightness-1.2.3.tar.gz` — 포터블 아카이브: `tar -xzf Brightness-1.2.3.tar.gz && cd brightness-plus-1.2.3 && ./install.sh`

체크섬은 `SHA256SUMS`에 있습니다.

## 사용법

애플리케이션 메뉴에서 «Яркость+»를 열거나 다음을 실행하세요:

```bash
brightness-plus
```

* **모니터** — 목록에서 모니터를 선택합니다. 각 모니터의 밝기·대비·어둡게 값이 따로 유지됩니다.
* **모니터 밝기** — 외부 모니터는 DDC/CI, 노트북은 KWin 또는 백라이트.
* **대비** — 외부 모니터는 DDC/CI(VCP 12), 노트북은 소프트웨어 ICC 곡선. 시작할 때 현재 대비를 읽어 기본값으로 저장합니다.
* **추가 어둡게** — 검은 오버레이; KDE 기본 슬라이더보다 더 어둡게 할 수 있습니다. 대비와 충돌하지 않습니다.
* **초기화** — 모든 모니터: 밝기 100 %, 어둡게 0 %, 대비는 시작할 때 읽은 값으로 복원.
* **PowerDevil 다시 시작** — `systemctl --user restart plasma-powerdevil.service`.

어둡게 값은 다시 실행해도 유지되지 않습니다 — 종료하면 화면이 정상으로 돌아옵니다. 외부 모니터의 대비는 모니터 자체에 저장되고, ICC 프로파일은 종료할 때 삭제됩니다.

### 단축키

«시스템 설정 → 단축키 → 명령»:

```bash
brightness-plus up 10      # 10 % 밝게
brightness-plus down 10    # 10 % 어둡게
brightness-plus set 70     # 모니터 밝기 70 %
brightness-plus dim 40     # 어둡게 40 %
brightness-plus contrast 70 # 대비 70 %
brightness-plus monitor 2  # 모니터 선택 (1..N)
brightness-plus reset      # 모두 기본값으로
brightness-plus powerdevil # PowerDevil 다시 시작
brightness-plus show       # 창 열기
brightness-plus quit       # 종료
```

## 동작 방식

* **밝기**는 `ddcutil --display N setvcp 10 V`로 쓰고 `getvcp 10`으로 검증합니다. 버스가 바쁘면 최대 3회 재시도합니다. `ddcutil`에 없는 출력(노트북, DDC/CI 미지원 화면)은 I2C를 건드리지 않고 `kscreenctl`/`kscreen-doctor`, 그다음 `/sys/class/backlight` 또는 `brightnessctl`을 사용합니다.
* **대비**는 DDC/CI 모니터에서 VCP 12에 쓰고 읽기로 검증합니다. 노트북과 DDC/CI 미지원 화면에서는 대비 곡선이 담긴 임시 ICC 프로파일을 만들어 `kscreenctl … set-icc-profile`(`kscreen-doctor output.<NAME>.iccProfilePath`에 해당)로 적용하고, 종료할 때 원래 프로파일을 복원합니다.
* **모니터 매칭**: KWin 출력(`kscreenctl list-outputs --json`)을 DRM 커넥터로 DDC 디스플레이와 연결합니다 (`card1-HDMI-A-1` → `HDMI-A-1`). 모니터마다 고유한 DDC 번호와 어둡게 오버레이가 있습니다.
* **디바운스와 잠금** — 슬라이더는 180 ms 디바운스를 사용하고, 모든 `ddcutil` 호출은 하나의 잠금을 공유하며 버스가 바쁠 때 재시도합니다(PowerDevil 충돌 방지).
* **어둡게** — `overlay` 레이어의 `zwlr_layer_shell_v1`을 사용하는 Wayland 전체 화면 창. `Qt.WindowTransparentForInput`을 켜고 입력 영역을 비워 두어 클릭을 가로채지 않습니다. 반투명을 위해 창을 만들기 전에 `QQuickWindow.setDefaultAlphaBuffer(True)`를 호출합니다.
* **트레이** — `libayatana-appindicator`를 통한 StatusNotifierItem: Qt 기본 `QSystemTrayIcon`은 Wayland의 Plasma에서 등록되지 않습니다.

## 제한 사항

* Wayland만 지원: KDE Plasma 6 또는 GNOME.
* GNOME에서 외부 모니터 밝기를 바꾸려면 `ddcutil`이 필요합니다. 없어도 어둡게 하기는 사용할 수 있습니다.
* **소프트웨어 대비는 일부 모니터에서 아티팩트를 일으킬 수 있습니다.** LG 등 패널에서 ICC/VCGT 곡선으로 대비를 낮추면 줄무늬나 흐린 화면이 나타날 수 있습니다. 100%가 안전합니다.
* DDC/CI의 품질과 가용성은 모니터, 케이블, 포트에 따라 다릅니다.
* 노트북의 소프트웨어 대비는 ICC 곡선입니다. KWin이 색상 프로파일을 적용하는 동안에만 동작하며 패널의 물리적 백라이트를 바꾸지 않습니다. HDR 화면에서는 동작이 다를 수 있습니다.
* Arch Linux / CachyOS의 KDE Plasma 6 및 GNOME Wayland에서 두 모니터를 포함해 테스트했습니다. 다른 배포판은 같은 소스로 빌드되지만 작성자가 테스트하지는 않았습니다——한 사람과 AI가 모든 배포판을 실제로 시험할 수는 없습니다.

## 제거

```bash
# 저장소 폴더에서 — 폴더가 없다면:
./uninstall.sh
~/.local/share/brightness-plus/uninstall.sh

# 패키지:
sudo apt remove brightness-plus    # Debian / Ubuntu
sudo dnf remove brightness-plus    # Fedora
sudo pacman -R brightness-plus     # Arch Linux
```

## 라이선스

MIT — [LICENSE](LICENSE) 참조.
