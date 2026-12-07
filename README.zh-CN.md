# 亮度+（Brightness+）

[English](README.md) · **简体中文** · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> 纯属娱乐，由 **DeepSeek V4.1 Flash** 氛围编程（vibe-coded）而成。别太当真 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

一款适用于 **KDE Plasma 6 & GNOME / Wayland** 的轻量级亮度工具，具有三种模式：

* **显示器亮度** — 0–100 %：外接显示器走 DDC/CI，笔记本走 KWin 或背光（`/sys/class/backlight`、`brightnessctl`）；
* **额外变暗** — 在所有窗口上方叠加 0–90 % 的黑色图层：可以比硬件最低亮度**更暗**；
* **对比度** — 0–100 %：外接显示器走 DDC/CI（VCP 12），笔记本和无 DDC/CI 的屏幕走 KWin 软件 ICC 曲线。

每个显示器单独设置：在窗口的列表中选择显示器。

图层通过 `zwlr_layer_shell_v1`（`LayerOverlay`）绘制，完全穿透鼠标和键盘，并显示在普通窗口和全屏窗口之上。KDE 绘制时不捕获输入，点击可以穿透。

![截图](docs/screenshot.png)

![GNOME 模式](docs/screenshot-gnome.png)

## 功能

* 显示器亮度、对比度、变暗滑块，「重置」按钮，当前后端指示（DDC/CI、KWin 或 Backlight）。
* 多显示器：每个显示器都有独立的亮度、对比度和变暗设置；在窗口中选择显示器。
* 「重启 PowerDevil」按钮 — 当亮度「卡住」或 KDE 将其重置时使用。
* 系统托盘图标：「打开」「重置」「退出」，标题中显示当前数值。
* 关闭窗口会隐藏到托盘，程序继续运行。
* 单实例：再次启动会把命令发送给已运行的进程。
* 「登录时自动启动」复选框 — 程序启动时最小化到托盘。窗口大小固定，无法全屏。
* 命令行命令 — 方便绑定全局快捷键。
* 无需 root、无需修改 KDE、无合成器后台特效。空闲时 CPU 占用 0 %。

## 环境要求

* KDE Plasma 6 或 GNOME，**Wayland** 会话（X11 下图层不可用）；
* `ddcutil` — 外接显示器通过 DDC/CI 控制（GNOME 下必需；KDE 下没有它可用 KWin 和背光）；
* `brightnessctl` — 可选，用于笔记本背光；
* `PySide6`（Qt 6 Quick）；
* `colord` — GNOME 下的 ICC 对比度；
* QML 模块：`layer-shell-qt`（KDE，可选）、`qqc2-desktop-style`（KDE，可选）；
* 托盘图标需要：`libayatana-appindicator`、`python-gobject`、`gtk3`（没有它们程序仍可运行，只是没有托盘图标）。

Arch Linux：

```bash
sudo pacman -S --needed ddcutil pyside6 colord \
    libayatana-appindicator python-gobject gtk3
# optional on KDE:
sudo pacman -S --needed layer-shell-qt qqc2-desktop-style
```

Debian / Ubuntu（从源码安装时；`.deb` 会自动安装依赖）：

```bash
sudo apt install ddcutil brightnessctl python3-pyside6.qml colord \
    qml6-module-qtquick-controls qml6-module-qtquick-layouts \
    libayatana-appindicator3-1 python3-gi gir1.2-ayatanaappindicator3-0.1
# optional on KDE:
sudo apt install qml6-module-org-kde-layershell
```

Fedora（`.rpm` 会自动安装依赖）：

```bash
sudo dnf install ddcutil brightnessctl python3-pyside6 colord \
    libayatana-appindicator-gtk3 python3-gobject gtk3
# optional on KDE:
sudo dnf install layer-shell-qt qqc2-desktop-style
```

确认显示器支持 DDC/CI：

```bash
ddcutil detect
ddcutil getvcp 10
```

## 安装

```bash
git clone https://github.com/emflekw/brightness-plus.git
cd brightness-plus
./install.sh
```

脚本会把文件安装到 `~/.local/share/brightness-plus`，创建
`~/.local/bin/brightness-plus` 命令，并在应用菜单中添加「Яркость+」条目。
请确保 `~/.local/bin` 在 `PATH` 中。

## 现成安装包

[Releases](https://github.com/emflekw/brightness-plus/releases) 页面提供现成安装包：

* `Brightness_1.2.2_all.deb` — Debian/Ubuntu：`sudo apt install ./Brightness_1.2.2_all.deb`
* `Brightness-1.2.2-1.noarch.rpm` — Fedora/openSUSE：`sudo dnf install ./Brightness-1.2.2-1.noarch.rpm`
* `brightness-plus-1.2.2-1-any.pkg.tar.zst` — Arch Linux：`sudo pacman -U ./brightness-plus-1.2.2-1-any.pkg.tar.zst`
* `Brightness-1.2.2.tar.gz` — 便携归档：`tar -xzf Brightness-1.2.2.tar.gz && cd brightness-plus-1.2.2 && ./install.sh`

校验和见 `SHA256SUMS`。

## 使用

从应用菜单打开「Яркость+」，或运行：

```bash
brightness-plus
```

* **显示器** — 在列表中选择显示器；每个显示器分别保存自己的亮度、对比度和变暗设置。
* **显示器亮度** — 外接显示器走 DDC/CI，笔记本走 KWin 或背光。
* **对比度** — 外接显示器走 DDC/CI（VCP 12），笔记本走软件 ICC 曲线。启动时读取显示器当前对比度并作为默认值。
* **额外变暗** — 黑色图层；比 KDE 自带滑块能做的更暗，与对比度不冲突。
* **重置** — 所有显示器：亮度 100 %，变暗 0 %，对比度恢复为启动时读取的值。
* **重启 PowerDevil** — `systemctl --user restart plasma-powerdevil.service`。

变暗数值不会在重启后保留 — 退出后屏幕恢复正常。外接显示器的对比度保存在显示器自身，ICC 配置文件在退出时删除。

### 快捷键

「系统设置 → 快捷键 → 命令」：

```bash
brightness-plus up 10      # 亮度 +10 %
brightness-plus down 10    # 亮度 -10 %
brightness-plus set 70     # 显示器亮度 70 %
brightness-plus dim 40     # 变暗 40 %
brightness-plus contrast 70 # 对比度 70 %
brightness-plus monitor 2  # 选择显示器（1..N）
brightness-plus reset      # 全部恢复默认
brightness-plus powerdevil # 重启 PowerDevil
brightness-plus show       # 打开窗口
brightness-plus quit       # 退出
```

## 工作原理

* **亮度** 通过 `ddcutil --display N setvcp 10 V` 写入，并用 `getvcp 10` 校验；总线忙时最多重试三次。如果输出不在 `ddcutil` 中（笔记本、无 DDC/CI 的屏幕），不会访问 I2C：改用 `kscreenctl`/`kscreen-doctor`，再退到 `/sys/class/backlight` 或 `brightnessctl`。
* **对比度** 对外接 DDC/CI 显示器写入 VCP 12 并读取校验。对笔记本和无 DDC/CI 的屏幕，会生成带对比度曲线的临时 ICC 配置文件，通过 `kscreenctl … set-icc-profile`（相当于 `kscreen-doctor output.<NAME>.iccProfilePath`）应用；退出时恢复原始配置文件。
* **显示器匹配**：KWin 的输出（`kscreenctl list-outputs --json`）按 DRM 连接器与 DDC 显示器关联（`card1-HDMI-A-1` → `HDMI-A-1`）。每个显示器都有自己的 DDC 编号和独立的变暗图层。
* **防抖与锁定** — 滑块操作有 180 毫秒防抖，所有 `ddcutil` 调用共用一个锁，并在总线忙时重试（避免与 PowerDevil 冲突）。
* **变暗** — 一个位于 `overlay` 层的 Wayland 全屏窗口，使用 `zwlr_layer_shell_v1`。启用了 `Qt.WindowTransparentForInput`，输入区域留空，因此不会拦截点击。为实现半透明，在创建窗口前调用 `QQuickWindow.setDefaultAlphaBuffer(True)`。
* **托盘** — 通过 `libayatana-appindicator` 的 StatusNotifierItem：Qt 自带的 `QSystemTrayIcon` 在 Wayland 的 Plasma 中不会注册。

## 限制

* 仅支持 Wayland：KDE Plasma 6 或 GNOME。
* GNOME 下外接显示器亮度需要 `ddcutil`。没有它，变暗仍可使用。
* **软件对比度在某些显示器上可能产生伪影。** 在 LG 等面板上，通过 ICC/VCGT 曲线降低对比度可能出现色带或画面发灰；100% 是安全值。
* DDC/CI 的质量和可用性取决于显示器、线缆和接口。
* 笔记本上的软件对比度是一条 ICC 曲线：只有当 KWin 应用色彩配置文件时才有效，并不会改变面板的物理背光。HDR 屏幕上的表现可能不同。
* 在 Arch Linux / CachyOS 的 KDE Plasma 6 和 GNOME Wayland 上测试过，包括两台显示器。其他发行版由同一份源码构建，但作者没有测试——一个人加 AI 无法实际测试每个发行版。

## 卸载

```bash
# 从仓库文件夹运行——如果文件夹已删除：
./uninstall.sh
~/.local/share/brightness-plus/uninstall.sh

# 软件包：
sudo apt remove brightness-plus    # Debian / Ubuntu
sudo dnf remove brightness-plus    # Fedora
sudo pacman -R brightness-plus     # Arch Linux
```

## 许可证

MIT — 参见 [LICENSE](LICENSE)。
