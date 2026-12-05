# Brightness+ (Яркость+)

[English](README.en.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · **한국어** · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.md) · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> 재미로 만들었고 **DeepSeek V4.1 Flash**로 바이브 코딩했습니다. 너무 진지하게 받아들이지 마세요 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

**KDE Plasma 6 / Wayland**용 가벼운 밝기 유틸리티로, 세 가지 모드가 있습니다:

* **모니터 밝기** — DDC/CI로 직접 제어, 0–100 % (KDE 기본 슬라이더와 같은 범위지만 쓰기 결과를 검증합니다);
* **추가 어둡게** — 모든 창 위에 0–90 % 검은 오버레이: 하드웨어 최소 밝기보다 **더 어둡게** 만들 수 있습니다;
* **추가 밝게** — 0–50 % 흰색 오버레이: 하드웨어 최대 밝기보다 **더 밝게** 만들 수 있습니다 (대비가 약간 낮아집니다).

설정은 모니터별로 따로 저장됩니다. 창의 목록에서 모니터를 선택하세요.

오버레이는 `zwlr_layer_shell_v1`(`LayerOverlay`)로 그려지며, 마우스와 키보드 입력을 완전히 통과하고 일반 창과 전체 화면 창 위에 표시됩니다. KDE는 입력을 가로채지 않고 그리므로 클릭이 그대로 전달됩니다.

![스크린샷](docs/screenshot.png)

## 기능

* 모니터 밝기·어둡게·밝게 슬라이더, «초기화» 버튼, DDC/CI 상태.
* 여러 모니터: 각 모니터마다 밝기·어둡게·밝게 설정이 따로 있습니다. 창에서 모니터를 선택하세요.
* «PowerDevil 다시 시작» 버튼 — 밝기가 «멈췄거나» KDE가 초기화했을 때 사용합니다.
* 시스템 트레이 아이콘: «열기», «초기화», «종료», 제목에 현재 값 표시.
* 창을 닫으면 트레이로 숨겨지고 앱은 계속 실행됩니다.
* 단일 인스턴스: 다시 실행하면 이미 실행 중인 프로세스에 명령을 전달합니다.
* «로그인 시 자동 시작» 체크박스 — 트레이로 최소화된 상태로 시작합니다. 창 크기는 고정되어 전체 화면으로 만들 수 없습니다.
* CLI 명령 — 전역 단축키에 연결하기 편리합니다.
* root 불필요, KDE 수정 불필요, 컴포지터 백그라운드 효과 없음. 유휴 시 CPU 0 %.

## 요구 사항

* KDE Plasma 6, **Wayland** 세션 (X11에서는 오버레이가 동작하지 않습니다);
* `ddcutil` — 모니터 밝기 접근;
* `PySide6` (Qt 6 Quick);
* QML 모듈: `kirigami`, `layer-shell-qt`, `qqc2-desktop-style`;
* 트레이 아이콘: `libayatana-appindicator`, `python-gobject`, `gtk3` (없어도 앱은 동작하지만 트레이 아이콘이 없습니다).

Arch Linux:

```bash
sudo pacman -S --needed ddcutil pyside6 kirigami layer-shell-qt \
    qqc2-desktop-style libayatana-appindicator python-gobject gtk3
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

* `Brightness_1.0.0_all.deb` — Debian/Ubuntu: `sudo apt install ./Brightness_1.0.0_all.deb`
* `Brightness-1.0.0-1.noarch.rpm` — Fedora/openSUSE: `sudo dnf install ./Brightness-1.0.0-1.noarch.rpm`
* `brightness-plus-1.0.0-1-any.pkg.tar.zst` — Arch Linux: `sudo pacman -U ./brightness-plus-1.0.0-1-any.pkg.tar.zst`
* `Brightness-1.0.0.tar.gz` — 포터블 아카이브: `tar -xzf Brightness-1.0.0.tar.gz && cd brightness-plus-1.0.0 && ./install.sh`

체크섬은 `SHA256SUMS`에 있습니다.

## 사용법

애플리케이션 메뉴에서 «Яркость+»를 열거나 다음을 실행하세요:

```bash
brightness-plus
```

* **모니터** — 목록에서 모니터를 선택합니다. 각 모니터의 밝기·어둡게·밝게 값이 따로 유지됩니다.
* **모니터 밝기** — DDC/CI를 통한 하드웨어 밝기.
* **추가 어둡게** — 검은 오버레이; KDE 기본 슬라이더보다 더 어둡게 할 수 있습니다.
* **추가 밝게** — 흰색 오버레이; 하드웨어 최대 밝기보다 더 밝게 할 수 있습니다. 어둡게와 밝게는 동시에 사용할 수 없습니다.
* **초기화** — 모든 모니터: 100 %, 어둡게와 밝게 0 %.
* **PowerDevil 다시 시작** — `systemctl --user restart plasma-powerdevil.service`.

어둡게/밝게 값은 다시 실행해도 유지되지 않습니다 — 종료하면 화면이 정상으로 돌아옵니다.

### 단축키

«시스템 설정 → 단축키 → 명령»:

```bash
brightness-plus up 10      # 10 % 밝게
brightness-plus down 10    # 10 % 어둡게
brightness-plus set 70     # 모니터 밝기 70 %
brightness-plus dim 40     # 어둡게 40 %
brightness-plus boost 25   # 밝게 25 %
brightness-plus monitor 2  # 모니터 선택 (1..N)
brightness-plus reset      # 모두 기본값으로
brightness-plus powerdevil # PowerDevil 다시 시작
brightness-plus show       # 창 열기
brightness-plus quit       # 종료
```

## 동작 방식

* **모니터 밝기**는 `ddcutil --display N setvcp 10 V`로 쓰고 `getvcp 10`으로 검증합니다. 실패하면 재시도한 뒤 `kscreen-doctor`로 대체합니다.
* **모니터 매칭**: KWin 출력(`kscreen-doctor -j`)을 DRM 커넥터로 DDC 디스플레이와 연결합니다 (`card1-HDMI-A-1` → `HDMI-A-1`). 모니터마다 고유한 DDC 번호와 어둡게 오버레이가 있습니다.
* **어둡게/밝게** — `overlay` 레이어의 `zwlr_layer_shell_v1`을 사용하는 Wayland 전체 화면 창. `Qt.WindowTransparentForInput`을 켜고 입력 영역을 비워 두어 클릭을 가로채지 않습니다. 반투명을 위해 창을 만들기 전에 `QQuickWindow.setDefaultAlphaBuffer(True)`를 호출합니다.
* **트레이** — `libayatana-appindicator`를 통한 StatusNotifierItem: Qt 기본 `QSystemTrayIcon`은 Wayland의 Plasma에서 등록되지 않습니다.

## 제한 사항

* Wayland와 KDE Plasma 6만 지원 (`org.kde.layershell` 사용).
* DDC/CI의 품질과 가용성은 모니터, 케이블, 포트에 따라 다릅니다.
* 소프트웨어 밝게는 검은색 수준을 높이므로 대비가 약간 낮아집니다 — 이 방식의 물리적 한계입니다.
* 다중 모니터 모드는 한 화면에서만 테스트했습니다: 두 번째 모니터가 고장 나서 두 화면을 동시에 사용하는 것은 검증하지 못했습니다. 코드는 여러 모니터를 지원하지만 테스트되지 않았습니다. Помянем.

## 제거

```bash
./uninstall.sh
```

## 라이선스

MIT — [LICENSE](LICENSE) 참조.
