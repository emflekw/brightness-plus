# Brightness+（Яркость+）

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · **日本語** · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> ネタで作り、**DeepSeek V4.1 Flash** で Vibe Coding したものです。あまり真面目に受け取らないでください 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

**KDE Plasma 6 & GNOME / Wayland** 向けの軽量な輝度ユーティリティ。3 つのモードがあります：

* **モニター輝度** — 0〜100 %：外付けモニターは DDC/CI、ノート PC は KWin またはバックライト（`/sys/class/backlight`、`brightnessctl`）；
* **追加の暗転** — すべてのウィンドウの上に黒い 0〜90 % のオーバーレイ：ハードウェアの最小輝度より**暗く**できます；
* **コントラスト** — 0〜100 %：外付けモニターは DDC/CI（VCP 12）、ノート PC と DDC/CI 非対応画面は KWin 経由のソフトウェア ICC カーブ。

設定はモニターごとです。ウィンドウ内のリストでモニターを選択してください。

オーバーレイは `zwlr_layer_shell_v1`（`LayerOverlay`）で描画され、マウスとキーボードを完全に透過し、通常のウィンドウや全画面ウィンドウの上に表示されます。KDE は入力を奪わずに描画するため、クリックはそのまま通ります。

![スクリーンショット](docs/screenshot.png)

![GNOME モード](docs/screenshot-gnome.png)

## 機能

* モニター輝度・コントラスト・暗転のスライダー、「リセット」ボタン、現在のバックエンド表示（DDC/CI、KWin、Backlight）。
* 複数モニター：それぞれに独立した輝度・コントラスト・暗転の設定。ウィンドウ内でモニターを選択します。
* 「PowerDevil を再起動」ボタン — 輝度が「固まった」ときや KDE にリセットされたときに使用します。
* システムトレイアイコン：「開く」「リセット」「終了」、タイトルに現在の値を表示。
* ウィンドウを閉じるとトレイに隠れ、アプリは動作を続けます。
* 単一インスタンス：再起動すると、既に動作中のプロセスにコマンドを送ります。
* 「ログイン時に自動起動」チェックボックス — トレイに最小化して起動します。ウィンドウは固定サイズで、全画面にはできません。
* CLI コマンド — グローバルショートカットに割り当てると便利です。
* root 不要、KDE の改変なし、コンポジタのバックグラウンドエフェクトなし。アイドル時の CPU 使用率は 0 %。

## 必要なもの

* KDE Plasma 6 または GNOME、**Wayland** セッション（X11 ではオーバーレイは動作しません）；
* `ddcutil` — 外付けモニターを DDC/CI で制御（GNOME では必須。KDE ではなくても KWin とバックライトで動作）；
* `brightnessctl` — 任意、ノート PC のバックライト用；
* `PySide6`（Qt 6 Quick）；
* `colord` — GNOME の ICC コントラスト用；
* QML モジュール：`layer-shell-qt`（KDE、任意）、`qqc2-desktop-style`（KDE、任意）；
* トレイアイコン用：`libayatana-appindicator`、`python-gobject`、`gtk3`（なくてもアプリは動作しますが、トレイアイコンは表示されません）。

Arch Linux：

```bash
sudo pacman -S --needed ddcutil pyside6 colord \
    libayatana-appindicator python-gobject gtk3
# optional on KDE:
sudo pacman -S --needed layer-shell-qt qqc2-desktop-style
```

Debian / Ubuntu（ソースからインストールする場合。`.deb` は依存関係を自動で導入します）：

```bash
sudo apt install ddcutil brightnessctl python3-pyside6.qml colord \
    qml6-module-qtquick-controls qml6-module-qtquick-layouts \
    libayatana-appindicator3-1 python3-gi gir1.2-ayatanaappindicator3-0.1
# optional on KDE:
sudo apt install qml6-module-org-kde-layershell
```

Fedora（`.rpm` は依存関係を自動で導入します）：

```bash
sudo dnf install ddcutil brightnessctl python3-pyside6 colord \
    libayatana-appindicator-gtk3 python3-gobject gtk3
# optional on KDE:
sudo dnf install layer-shell-qt qqc2-desktop-style
```

モニターが DDC/CI に応答するか確認します：

```bash
ddcutil detect
ddcutil getvcp 10
```

## インストール

```bash
git clone https://github.com/emflekw/brightness-plus.git
cd brightness-plus
./install.sh
```

スクリプトはファイルを `~/.local/share/brightness-plus` に配置し、
`~/.local/bin/brightness-plus` コマンドを作成し、アプリケーションメニューに
「Яркость+」を追加します。`~/.local/bin` が `PATH` にあることを確認してください。

## 配布パッケージ

[リリース](https://github.com/emflekw/brightness-plus/releases) にビルド済みパッケージがあります：

* `Brightness_1.2.3_all.deb` — Debian/Ubuntu：`sudo apt install ./Brightness_1.2.3_all.deb`
* `Brightness-1.2.3-1.noarch.rpm` — Fedora/openSUSE：`sudo dnf install ./Brightness-1.2.3-1.noarch.rpm`
* `brightness-plus-1.2.3-1-any.pkg.tar.zst` — Arch Linux：`sudo pacman -U ./brightness-plus-1.2.3-1-any.pkg.tar.zst`
* `Brightness-1.2.3.tar.gz` — ポータブルアーカイブ：`tar -xzf Brightness-1.2.3.tar.gz && cd brightness-plus-1.2.3 && ./install.sh`

チェックサムは `SHA256SUMS` にあります。

## 使い方

アプリケーションメニューから「Яркость+」を開くか、次を実行します：

```bash
brightness-plus
```

* **モニター** — リストからモニターを選択します。それぞれの輝度・コントラスト・暗転は個別に保持されます。
* **モニター輝度** — 外付けモニターは DDC/CI、ノート PC は KWin またはバックライト。
* **コントラスト** — 外付けモニターは DDC/CI（VCP 12）、ノート PC はソフトウェア ICC カーブ。起動時に現在のコントラストを読み取り、既定値として保存します。
* **追加の暗転** — 黒いオーバーレイ。KDE 標準スライダーより暗くできます。コントラストとは競合しません。
* **リセット** — すべてのモニター：輝度 100 %、暗転 0 %、コントラストは起動時に読み取った値に戻します。
* **PowerDevil を再起動** — `systemctl --user restart plasma-powerdevil.service`。

暗転の値は再起動後には保持されません — 終了すると画面は通常の状態に戻ります。外付けモニターのコントラストはモニター自体に保存され、ICC プロファイルは終了時に削除されます。

### ショートカット

「システム設定 → ショートカット → コマンド」：

```bash
brightness-plus up 10      # 10 % 明るく
brightness-plus down 10    # 10 % 暗く
brightness-plus set 70     # モニター輝度 70 %
brightness-plus dim 40     # 暗転 40 %
brightness-plus contrast 70 # コントラスト 70 %
brightness-plus monitor 2  # モニターを選択（1..N）
brightness-plus reset      # すべて初期値に戻す
brightness-plus powerdevil # PowerDevil を再起動
brightness-plus show       # ウィンドウを開く
brightness-plus quit       # 終了
```

## 仕組み

* **輝度** は `ddcutil --display N setvcp 10 V` で書き込み、`getvcp 10` で検証します。バスが混雑しているときは最大 3 回再試行します。出力が `ddcutil` にない場合（ノート PC、DDC/CI 非対応画面）、I2C には触れず、`kscreenctl`/`kscreen-doctor`、次に `/sys/class/backlight` または `brightnessctl` を使用します。
* **コントラスト** は DDC/CI モニターでは VCP 12 に書き込み、読み取りで検証します。ノート PC と DDC/CI 非対応画面では、コントラストカーブを含む一時 ICC プロファイルを生成し、`kscreenctl … set-icc-profile`（`kscreen-doctor output.<NAME>.iccProfilePath` 相当）で適用します。終了時には元のプロファイルを復元します。
* **モニターの対応付け**：KWin の出力（`kscreenctl list-outputs --json`）を DRM コネクタで DDC ディスプレイと関連付けます（`card1-HDMI-A-1` → `HDMI-A-1`）。モニターごとに独自の DDC 番号と暗転オーバーレイを持ちます。
* **デバウンスとロック** — スライダーは 180 ms のデバウンス付きで、すべての `ddcutil` 呼び出しは 1 つのロックを共有し、バス混雑時は再試行します（PowerDevil との競合対策）。
* **暗転** — `overlay` レイヤー上の `zwlr_layer_shell_v1` を使った Wayland の全画面ウィンドウ。`Qt.WindowTransparentForInput` を有効にし、入力リージョンを空にしているため、クリックを遮りません。半透明のために、ウィンドウ作成前に `QQuickWindow.setDefaultAlphaBuffer(True)` を呼びます。
* **トレイ** — `libayatana-appindicator` による StatusNotifierItem：Qt 標準の `QSystemTrayIcon` は Wayland の Plasma では登録されません。

## 制限事項

* Wayland のみ対応：KDE Plasma 6 または GNOME。
* GNOME で外付けモニターの輝度を変えるには `ddcutil` が必要です。なくても暗転は使えます。
* **ソフトウェアのコントラストは一部のモニターでアーティファクトを起こすことがあります。** LG などのパネルでは ICC/VCGT カーブでコントラストを下げると縞や白っぽい画像になる場合があります。100% が安全です。
* DDC/CI の品質と可用性はモニター、ケーブル、ポートに依存します。
* ノート PC のソフトウェアコントラストは ICC カーブです。KWin がカラープロファイルを適用している間だけ有効で、パネルの物理的なバックライトは変わりません。HDR 画面では動作が異なる場合があります。
* Arch Linux / CachyOS の KDE Plasma 6 と GNOME Wayland で、2 台のモニターを含めてテスト済みです。他のディストリビューションは同じソースからビルドされますが、作者によるテストはありません——一人と AI ではすべてのディストリビューションを実際に試すことはできません。

## アンインストール

```bash
# リポジトリのフォルダーから — 削除済みの場合は:
./uninstall.sh
~/.local/share/brightness-plus/uninstall.sh

# パッケージ:
sudo apt remove brightness-plus    # Debian / Ubuntu
sudo dnf remove brightness-plus    # Fedora
sudo pacman -R brightness-plus     # Arch Linux
```

## ライセンス

MIT — [LICENSE](LICENSE) を参照してください。
