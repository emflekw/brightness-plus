# Brightness+（Яркость+）

[English](README.en.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · **日本語** · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.md) · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> ネタで作り、**DeepSeek V4.1 Flash** で Vibe Coding したものです。あまり真面目に受け取らないでください 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

**KDE Plasma 6 / Wayland** 向けの軽量な輝度ユーティリティ。3 つのモードがあります：

* **モニター輝度** — DDC/CI で直接 0〜100 %（KDE 標準スライダーと同じ範囲ですが、書き込みを検証します）；
* **追加の暗転** — すべてのウィンドウの上に黒い 0〜90 % のオーバーレイ：ハードウェアの最小輝度より**暗く**できます；
* **追加の増光** — 白い 0〜50 % のオーバーレイ：ハードウェアの最大輝度より**明るく**できます（コントラストは少し低下します）。

設定はモニターごとです。ウィンドウ内のリストでモニターを選択してください。

オーバーレイは `zwlr_layer_shell_v1`（`LayerOverlay`）で描画され、マウスとキーボードを完全に透過し、通常のウィンドウや全画面ウィンドウの上に表示されます。KDE は入力を奪わずに描画するため、クリックはそのまま通ります。

![スクリーンショット](docs/screenshot.png)

## 機能

* モニター輝度・暗転・増光のスライダー、「リセット」ボタン、DDC/CI の状態表示。
* 複数モニター：それぞれに独立した輝度・暗転・増光の設定。ウィンドウ内でモニターを選択します。
* 「PowerDevil を再起動」ボタン — 輝度が「固まった」ときや KDE にリセットされたときに使用します。
* システムトレイアイコン：「開く」「リセット」「終了」、タイトルに現在の値を表示。
* ウィンドウを閉じるとトレイに隠れ、アプリは動作を続けます。
* 単一インスタンス：再起動すると、既に動作中のプロセスにコマンドを送ります。
* 「ログイン時に自動起動」チェックボックス — トレイに最小化して起動します。ウィンドウは固定サイズで、全画面にはできません。
* CLI コマンド — グローバルショートカットに割り当てると便利です。
* root 不要、KDE の改変なし、コンポジタのバックグラウンドエフェクトなし。アイドル時の CPU 使用率は 0 %。

## 必要なもの

* KDE Plasma 6、**Wayland** セッション（X11 ではオーバーレイは動作しません）；
* `ddcutil` — モニター輝度へのアクセス；
* `PySide6`（Qt 6 Quick）；
* QML モジュール：`kirigami`、`layer-shell-qt`、`qqc2-desktop-style`；
* トレイアイコン用：`libayatana-appindicator`、`python-gobject`、`gtk3`（なくてもアプリは動作しますが、トレイアイコンは表示されません）。

Arch Linux：

```bash
sudo pacman -S --needed ddcutil pyside6 kirigami layer-shell-qt \
    qqc2-desktop-style libayatana-appindicator python-gobject gtk3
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

* `Brightness_1.0.0_all.deb` — Debian/Ubuntu：`sudo apt install ./Brightness_1.0.0_all.deb`
* `Brightness-1.0.0-1.noarch.rpm` — Fedora/openSUSE：`sudo dnf install ./Brightness-1.0.0-1.noarch.rpm`
* `brightness-plus-1.0.0-1-any.pkg.tar.zst` — Arch Linux：`sudo pacman -U ./brightness-plus-1.0.0-1-any.pkg.tar.zst`
* `Brightness-1.0.0.tar.gz` — ポータブルアーカイブ：`tar -xzf Brightness-1.0.0.tar.gz && cd brightness-plus-1.0.0 && ./install.sh`

チェックサムは `SHA256SUMS` にあります。

## 使い方

アプリケーションメニューから「Яркость+」を開くか、次を実行します：

```bash
brightness-plus
```

* **モニター** — リストからモニターを選択します。それぞれの輝度・暗転・増光は個別に保持されます。
* **モニター輝度** — DDC/CI によるハードウェア輝度。
* **追加の暗転** — 黒いオーバーレイ。KDE 標準スライダーより暗くできます。
* **追加の増光** — 白いオーバーレイ。ハードウェアの最大輝度より明るくできます。暗転と増光は排他的です。
* **リセット** — すべてのモニター：100 %、暗転と増光は 0 %。
* **PowerDevil を再起動** — `systemctl --user restart plasma-powerdevil.service`。

暗転・増光の値は再起動後には保持されません — 終了すると画面は通常の状態に戻ります。

### ショートカット

「システム設定 → ショートカット → コマンド」：

```bash
brightness-plus up 10      # 10 % 明るく
brightness-plus down 10    # 10 % 暗く
brightness-plus set 70     # モニター輝度 70 %
brightness-plus dim 40     # 暗転 40 %
brightness-plus boost 25   # 増光 25 %
brightness-plus monitor 2  # モニターを選択（1..N）
brightness-plus reset      # すべて初期値に戻す
brightness-plus powerdevil # PowerDevil を再起動
brightness-plus show       # ウィンドウを開く
brightness-plus quit       # 終了
```

## 仕組み

* **モニター輝度** は `ddcutil --display N setvcp 10 V` で書き込み、`getvcp 10` で検証します。失敗時は再試行し、その後 `kscreen-doctor` にフォールバックします。
* **モニターの対応付け**：KWin の出力（`kscreen-doctor -j`）を DRM コネクタで DDC ディスプレイと関連付けます（`card1-HDMI-A-1` → `HDMI-A-1`）。モニターごとに独自の DDC 番号と暗転オーバーレイを持ちます。
* **暗転・増光** — `overlay` レイヤー上の `zwlr_layer_shell_v1` を使った Wayland の全画面ウィンドウ。`Qt.WindowTransparentForInput` を有効にし、入力リージョンを空にしているため、クリックを遮りません。半透明のために、ウィンドウ作成前に `QQuickWindow.setDefaultAlphaBuffer(True)` を呼びます。
* **トレイ** — `libayatana-appindicator` による StatusNotifierItem：Qt 標準の `QSystemTrayIcon` は Wayland の Plasma では登録されません。

## 制限事項

* Wayland と KDE Plasma 6 のみ対応（`org.kde.layershell` を使用）。
* DDC/CI の品質と可用性はモニター、ケーブル、ポートに依存します。
* ソフトウェア増光は黒レベルを上げるため、コントラストが少し低下します — この方式の物理的な制限です。
* マルチモニター機能は 1 画面でのみテストしました：2 台目のモニターが壊れたため、2 画面同時での動作は確認できていません。コードは複数モニターに対応していますが、未テストです。 Помянем.

## アンインストール

```bash
./uninstall.sh
```

## ライセンス

MIT — [LICENSE](LICENSE) を参照してください。
