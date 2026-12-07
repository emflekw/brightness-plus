# 亮度+（Brightness+）

[English](README.md) · [简体中文](README.zh-CN.md) · **繁體中文** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> 純屬娛樂，由 **DeepSeek V4.1 Flash** 氛圍編程（vibe-coded）而成。別太當真 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

一款適用於 **KDE Plasma 6 & GNOME / Wayland** 的輕量級亮度工具，具備三種模式：

* **螢幕亮度** — 0–100 %：外接螢幕走 DDC/CI，筆電走 KWin 或背光（`/sys/class/backlight`、`brightnessctl`）；
* **額外變暗** — 在所有視窗上方疊加 0–90 % 的黑色圖層：可以比硬體最低亮度**更暗**；
* **對比度** — 0–100 %：外接螢幕走 DDC/CI（VCP 12），筆電和無 DDC/CI 的螢幕走 KWin 軟體 ICC 曲線。

每台螢幕單獨設定：在視窗的列表中選擇螢幕。

圖層透過 `zwlr_layer_shell_v1`（`LayerOverlay`）繪製，完全穿透滑鼠與鍵盤，並顯示在一般視窗與全螢幕視窗之上。KDE 繪製時不擷取輸入，點擊可以穿透。

![螢幕截圖](docs/screenshot.png)

![GNOME 模式](docs/screenshot-gnome.png)

## 功能

* 螢幕亮度、對比度、變暗滑桿，「重設」按鈕，目前後端指示（DDC/CI、KWin 或 Backlight）。
* 多螢幕：每台螢幕都有獨立的亮度、對比度與變暗設定；在視窗中選擇螢幕。
* 「重新啟動 PowerDevil」按鈕 — 當亮度「卡住」或 KDE 將其重設時使用。
* 系統匣圖示：「開啟」「重設」「結束」，標題中顯示目前數值。
* 關閉視窗會隱藏到系統匣，程式繼續執行。
* 單一實例：再次啟動會把指令傳送給已執行的程序。
* 「登入時自動啟動」核取方塊 — 程式啟動時最小化到系統匣。視窗大小固定，無法全螢幕。
* 命令列指令 — 方便綁定全域快速鍵。
* 無需 root、無需修改 KDE、無合成器背景特效。閒置時 CPU 使用率 0 %。

## 系統需求

* KDE Plasma 6 或 GNOME，**Wayland** 工作階段（X11 下圖層無法使用）；
* `ddcutil` — 外接螢幕透過 DDC/CI 控制（GNOME 下必需；KDE 下沒有它可用 KWin 和背光）；
* `brightnessctl` — 可選，用於筆電背光；
* `PySide6`（Qt 6 Quick）；
* `colord` — GNOME 下的 ICC 對比度；
* QML 模組：`layer-shell-qt`（KDE，可選）、`qqc2-desktop-style`（KDE，可選）；
* 系統匣圖示需要：`libayatana-appindicator`、`python-gobject`、`gtk3`（沒有它們程式仍可執行，只是沒有系統匣圖示）。

Arch Linux：

```bash
sudo pacman -S --needed ddcutil pyside6 colord \
    libayatana-appindicator python-gobject gtk3
# optional on KDE:
sudo pacman -S --needed layer-shell-qt qqc2-desktop-style
```

Debian / Ubuntu（從原始碼安裝時；`.deb` 會自動安裝相依套件）：

```bash
sudo apt install ddcutil brightnessctl python3-pyside6.qml colord \
    qml6-module-qtquick-controls qml6-module-qtquick-layouts \
    libayatana-appindicator3-1 python3-gi gir1.2-ayatanaappindicator3-0.1
# optional on KDE:
sudo apt install qml6-module-org-kde-layershell
```

Fedora（`.rpm` 會自動安裝相依套件）：

```bash
sudo dnf install ddcutil brightnessctl python3-pyside6 colord \
    libayatana-appindicator-gtk3 python3-gobject gtk3
# optional on KDE:
sudo dnf install layer-shell-qt qqc2-desktop-style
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

* `Brightness_1.2.2_all.deb` — Debian/Ubuntu：`sudo apt install ./Brightness_1.2.2_all.deb`
* `Brightness-1.2.2-1.noarch.rpm` — Fedora/openSUSE：`sudo dnf install ./Brightness-1.2.2-1.noarch.rpm`
* `brightness-plus-1.2.2-1-any.pkg.tar.zst` — Arch Linux：`sudo pacman -U ./brightness-plus-1.2.2-1-any.pkg.tar.zst`
* `Brightness-1.2.2.tar.gz` — 可攜式封存：`tar -xzf Brightness-1.2.2.tar.gz && cd brightness-plus-1.2.2 && ./install.sh`

校驗碼見 `SHA256SUMS`。

## 使用方式

從應用程式選單開啟「Яркость+」，或執行：

```bash
brightness-plus
```

* **螢幕** — 在列表中選擇螢幕；每台螢幕分別保存自己的亮度、對比度與變暗設定。
* **螢幕亮度** — 外接螢幕走 DDC/CI，筆電走 KWin 或背光。
* **對比度** — 外接螢幕走 DDC/CI（VCP 12），筆電走軟體 ICC 曲線。啟動時讀取螢幕目前對比度並作為預設值。
* **額外變暗** — 黑色圖層；比 KDE 內建滑桿能做的更暗，與對比度不衝突。
* **重設** — 所有螢幕：亮度 100 %，變暗 0 %，對比度恢復為啟動時讀取的值。
* **重新啟動 PowerDevil** — `systemctl --user restart plasma-powerdevil.service`。

變暗數值不會在重新啟動後保留 — 結束後螢幕恢復正常。外接螢幕的對比度保存在螢幕本身，ICC 設定檔會在結束時刪除。

### 快速鍵

「系統設定 → 快速鍵 → 命令」：

```bash
brightness-plus up 10      # 亮度 +10 %
brightness-plus down 10    # 亮度 -10 %
brightness-plus set 70     # 螢幕亮度 70 %
brightness-plus dim 40     # 變暗 40 %
brightness-plus contrast 70 # 對比度 70 %
brightness-plus monitor 2  # 選擇螢幕（1..N）
brightness-plus reset      # 全部恢復預設
brightness-plus powerdevil # 重新啟動 PowerDevil
brightness-plus show       # 開啟視窗
brightness-plus quit       # 結束
```

## 運作原理

* **亮度** 透過 `ddcutil --display N setvcp 10 V` 寫入，並用 `getvcp 10` 驗證；匯流排忙碌時最多重試三次。如果輸出不在 `ddcutil` 中（筆電、無 DDC/CI 的螢幕），不會碰 I2C：改用 `kscreenctl`/`kscreen-doctor`，再退回 `/sys/class/backlight` 或 `brightnessctl`。
* **對比度** 對外接 DDC/CI 螢幕寫入 VCP 12 並讀取驗證。對筆電和無 DDC/CI 的螢幕，會產生帶對比度曲線的暫存 ICC 設定檔，透過 `kscreenctl … set-icc-profile`（相當於 `kscreen-doctor output.<NAME>.iccProfilePath`）套用；結束時還原原始設定檔。
* **螢幕配對**：KWin 的輸出（`kscreenctl list-outputs --json`）依 DRM 連接器與 DDC 螢幕關聯（`card1-HDMI-A-1` → `HDMI-A-1`）。每台螢幕都有自己的 DDC 編號與獨立的變暗圖層。
* **防抖與鎖定** — 滑桿操作有 180 毫秒防抖，所有 `ddcutil` 呼叫共用一個鎖，並在匯流排忙碌時重試（避免與 PowerDevil 衝突）。
* **變暗** — 一個位於 `overlay` 層的 Wayland 全螢幕視窗，使用 `zwlr_layer_shell_v1`。啟用了 `Qt.WindowTransparentForInput`，輸入區域留空，因此不會攔截點擊。為了半透明效果，在建立視窗前呼叫 `QQuickWindow.setDefaultAlphaBuffer(True)`。
* **系統匣** — 透過 `libayatana-appindicator` 的 StatusNotifierItem：Qt 內建的 `QSystemTrayIcon` 在 Wayland 的 Plasma 中不會註冊。

## 限制

* 僅支援 Wayland：KDE Plasma 6 或 GNOME。
* GNOME 下外接螢幕亮度需要 `ddcutil`。沒有它，變暗仍可使用。
* **軟體對比度在某些螢幕上可能產生偽影。** 在 LG 等面板上，透過 ICC/VCGT 曲線降低對比度可能出現色帶或畫面泛白；100% 是安全值。
* DDC/CI 的品質與可用性取決於螢幕、線材與連接埠。
* 筆電上的軟體對比度是一條 ICC 曲線：只有在 KWin 套用色彩設定檔時才有效，並不會改變面板的物理背光。HDR 螢幕上的行為可能不同。
* 在 Arch Linux / CachyOS 的 KDE Plasma 6 和 GNOME Wayland 上測試過，包括兩台螢幕。其他發行版由同一份原始碼建置，但作者沒有測試——一個人加 AI 無法實際測試每個發行版。

## 移除

```bash
# 從儲存庫資料夾執行——如果資料夾已刪除：
./uninstall.sh
~/.local/share/brightness-plus/uninstall.sh

# 套件：
sudo apt remove brightness-plus    # Debian / Ubuntu
sudo dnf remove brightness-plus    # Fedora
sudo pacman -R brightness-plus     # Arch Linux
```

## 授權

MIT — 參見 [LICENSE](LICENSE)。
