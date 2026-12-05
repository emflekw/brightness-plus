# 亮度+（Brightness+）

[English](README.en.md) · [简体中文](README.zh-CN.md) · **繁體中文** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.md) · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> 純屬娛樂，由 **DeepSeek V4.1 Flash** 氛圍編程（vibe-coded）而成。別太當真 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

一款適用於 **KDE Plasma 6 / Wayland** 的輕量級亮度工具，具備三種模式：

* **螢幕亮度** — 透過 DDC/CI 直接控制，0–100 %（與 KDE 內建滑桿範圍相同，但會驗證寫入結果）；
* **額外變暗** — 在所有視窗上方疊加 0–90 % 的黑色圖層：可以比硬體最低亮度**更暗**；
* **額外提亮** — 疊加 0–50 % 的白色圖層：可以比硬體最高亮度**更亮**（代價是對比度略微下降）。

每台螢幕單獨設定：在視窗的列表中選擇螢幕。

圖層透過 `zwlr_layer_shell_v1`（`LayerOverlay`）繪製，完全穿透滑鼠與鍵盤，並顯示在一般視窗與全螢幕視窗之上。KDE 繪製時不擷取輸入，點擊可以穿透。

![螢幕截圖](docs/screenshot.png)

## 功能

* 螢幕亮度、變暗、提亮滑桿，「重設」按鈕，DDC/CI 狀態。
* 多螢幕：每台螢幕都有獨立的亮度、變暗與提亮設定；在視窗中選擇螢幕。
* 「重新啟動 PowerDevil」按鈕 — 當亮度「卡住」或 KDE 將其重設時使用。
* 系統匣圖示：「開啟」「重設」「結束」，標題中顯示目前數值。
* 關閉視窗會隱藏到系統匣，程式繼續執行。
* 單一實例：再次啟動會把指令傳送給已執行的程序。
* 「登入時自動啟動」核取方塊 — 程式啟動時最小化到系統匣。視窗大小固定，無法全螢幕。
* 命令列指令 — 方便綁定全域快速鍵。
* 無需 root、無需修改 KDE、無合成器背景特效。閒置時 CPU 使用率 0 %。

## 系統需求

* KDE Plasma 6，**Wayland** 工作階段（X11 下圖層無法使用）；
* `ddcutil` — 存取螢幕亮度；
* `PySide6`（Qt 6 Quick）；
* QML 模組：`kirigami`、`layer-shell-qt`、`qqc2-desktop-style`；
* 系統匣圖示需要：`libayatana-appindicator`、`python-gobject`、`gtk3`（沒有它們程式仍可執行，只是沒有系統匣圖示）。

Arch Linux：

```bash
sudo pacman -S --needed ddcutil pyside6 kirigami layer-shell-qt \
    qqc2-desktop-style libayatana-appindicator python-gobject gtk3
```

確認螢幕支援 DDC/CI：

```bash
ddcutil detect
ddcutil getvcp 10
```

## 安裝

```bash
git clone https://github.com/emflekw/brightness-plus.git
cd brightness-plus
./install.sh
```

腳本會將檔案安裝到 `~/.local/share/brightness-plus`，建立
`~/.local/bin/brightness-plus` 指令，並在應用程式選單中加入「Яркость+」項目。
請確認 `~/.local/bin` 在 `PATH` 中。

## 現成安裝包

[Releases](https://github.com/emflekw/brightness-plus/releases) 頁面提供現成安裝包：

* `Brightness_1.0.0_all.deb` — Debian/Ubuntu：`sudo apt install ./Brightness_1.0.0_all.deb`
* `Brightness-1.0.0-1.noarch.rpm` — Fedora/openSUSE：`sudo dnf install ./Brightness-1.0.0-1.noarch.rpm`
* `brightness-plus-1.0.0-1-any.pkg.tar.zst` — Arch Linux：`sudo pacman -U ./brightness-plus-1.0.0-1-any.pkg.tar.zst`
* `Brightness-1.0.0.tar.gz` — 可攜式封存：`tar -xzf Brightness-1.0.0.tar.gz && cd brightness-plus-1.0.0 && ./install.sh`

校驗碼見 `SHA256SUMS`。

## 使用方式

從應用程式選單開啟「Яркость+」，或執行：

```bash
brightness-plus
```

* **螢幕** — 在列表中選擇螢幕；每台螢幕分別保存自己的亮度、變暗與提亮設定。
* **螢幕亮度** — 透過 DDC/CI 控制的硬體亮度。
* **額外變暗** — 黑色圖層；比 KDE 內建滑桿能做的更暗。
* **額外提亮** — 白色圖層；比硬體最高亮度更亮。變暗與提亮互斥。
* **重設** — 所有螢幕：100 %，變暗與提亮 0 %。
* **重新啟動 PowerDevil** — `systemctl --user restart plasma-powerdevil.service`。

變暗/提亮數值不會在重新啟動後保留 — 結束後螢幕恢復正常。

### 快速鍵

「系統設定 → 快速鍵 → 命令」：

```bash
brightness-plus up 10      # 亮度 +10 %
brightness-plus down 10    # 亮度 -10 %
brightness-plus set 70     # 螢幕亮度 70 %
brightness-plus dim 40     # 變暗 40 %
brightness-plus boost 25   # 提亮 25 %
brightness-plus monitor 2  # 選擇螢幕（1..N）
brightness-plus reset      # 全部恢復預設
brightness-plus powerdevil # 重新啟動 PowerDevil
brightness-plus show       # 開啟視窗
brightness-plus quit       # 結束
```

## 運作原理

* **螢幕亮度** 透過 `ddcutil --display N setvcp 10 V` 寫入，並用 `getvcp 10` 驗證；失敗時重試，再退回 `kscreen-doctor`。
* **螢幕配對**：KWin 的輸出（`kscreen-doctor -j`）依 DRM 連接器與 DDC 螢幕關聯（`card1-HDMI-A-1` → `HDMI-A-1`）。每台螢幕都有自己的 DDC 編號與獨立的變暗圖層。
* **變暗/提亮** — 一個位於 `overlay` 層的 Wayland 全螢幕視窗，使用 `zwlr_layer_shell_v1`。啟用了 `Qt.WindowTransparentForInput`，輸入區域留空，因此不會攔截點擊。為了半透明效果，在建立視窗前呼叫 `QQuickWindow.setDefaultAlphaBuffer(True)`。
* **系統匣** — 透過 `libayatana-appindicator` 的 StatusNotifierItem：Qt 內建的 `QSystemTrayIcon` 在 Wayland 的 Plasma 中不會註冊。

## 限制

* 僅支援 Wayland 與 KDE Plasma 6（使用 `org.kde.layershell`）。
* DDC/CI 的品質與可用性取決於螢幕、線材與連接埠。
* 軟體提亮會抬高黑位，因此對比度會略微下降 — 這是此方案的物理限制。
* 多螢幕模式只在單一螢幕上測試過：第二台螢幕壞了，因此無法驗證兩台螢幕同時運作。程式碼支援多螢幕，但未經測試。 Помянем.

## 移除

```bash
./uninstall.sh
```

## 授權

MIT — 參見 [LICENSE](LICENSE)。
