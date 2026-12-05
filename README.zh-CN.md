# 亮度+（Brightness+）

[English](README.en.md) · **简体中文** · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.md) · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> 纯属娱乐，由 **DeepSeek V4.1 Flash** 氛围编程（vibe-coded）而成。别太当真 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

一款适用于 **KDE Plasma 6 / Wayland** 的轻量级亮度工具，具有三种模式：

* **显示器亮度** — 通过 DDC/CI 直接控制，0–100 %（与 KDE 自带滑块范围相同，但会校验写入结果）；
* **额外变暗** — 在所有窗口上方叠加 0–90 % 的黑色图层：可以比硬件最低亮度**更暗**；
* **额外提亮** — 叠加 0–50 % 的白色图层：可以比硬件最高亮度**更亮**（代价是对比度略有下降）。

每个显示器单独设置：在窗口的列表中选择显示器。

图层通过 `zwlr_layer_shell_v1`（`LayerOverlay`）绘制，完全穿透鼠标和键盘，并显示在普通窗口和全屏窗口之上。KDE 绘制时不捕获输入，点击可以穿透。

![截图](docs/screenshot.png)

## 功能

* 显示器亮度、变暗、提亮滑块，「重置」按钮，DDC/CI 状态。
* 多显示器：每个显示器都有独立的亮度、变暗和提亮设置；在窗口中选择显示器。
* 「重启 PowerDevil」按钮 — 当亮度「卡住」或 KDE 将其重置时使用。
* 系统托盘图标：「打开」「重置」「退出」，标题中显示当前数值。
* 关闭窗口会隐藏到托盘，程序继续运行。
* 单实例：再次启动会把命令发送给已运行的进程。
* 「登录时自动启动」复选框 — 程序启动时最小化到托盘。窗口大小固定，无法全屏。
* 命令行命令 — 方便绑定全局快捷键。
* 无需 root、无需修改 KDE、无合成器后台特效。空闲时 CPU 占用 0 %。

## 环境要求

* KDE Plasma 6，**Wayland** 会话（X11 下图层不可用）；
* `ddcutil` — 访问显示器亮度；
* `PySide6`（Qt 6 Quick）；
* QML 模块：`kirigami`、`layer-shell-qt`、`qqc2-desktop-style`；
* 托盘图标需要：`libayatana-appindicator`、`python-gobject`、`gtk3`（没有它们程序仍可运行，只是没有托盘图标）。

Arch Linux：

```bash
sudo pacman -S --needed ddcutil pyside6 kirigami layer-shell-qt \
    qqc2-desktop-style libayatana-appindicator python-gobject gtk3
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

* `Brightness_1.0.0_all.deb` — Debian/Ubuntu：`sudo apt install ./Brightness_1.0.0_all.deb`
* `Brightness-1.0.0-1.noarch.rpm` — Fedora/openSUSE：`sudo dnf install ./Brightness-1.0.0-1.noarch.rpm`
* `brightness-plus-1.0.0-1-any.pkg.tar.zst` — Arch Linux：`sudo pacman -U ./brightness-plus-1.0.0-1-any.pkg.tar.zst`
* `Brightness-1.0.0.tar.gz` — 便携归档：`tar -xzf Brightness-1.0.0.tar.gz && cd brightness-plus-1.0.0 && ./install.sh`

校验和见 `SHA256SUMS`。

## 使用

从应用菜单打开「Яркость+」，或运行：

```bash
brightness-plus
```

* **显示器** — 在列表中选择显示器；每个显示器分别保存自己的亮度、变暗和提亮设置。
* **显示器亮度** — 通过 DDC/CI 控制的硬件亮度。
* **额外变暗** — 黑色图层；比 KDE 自带滑块能做的更暗。
* **额外提亮** — 白色图层；比硬件最高亮度更亮。变暗和提亮互斥。
* **重置** — 所有显示器：100 %，变暗和提亮 0 %。
* **重启 PowerDevil** — `systemctl --user restart plasma-powerdevil.service`。

变暗/提亮数值不会在重启后保留 — 退出后屏幕恢复正常。

### 快捷键

「系统设置 → 快捷键 → 命令」：

```bash
brightness-plus up 10      # 亮度 +10 %
brightness-plus down 10    # 亮度 -10 %
brightness-plus set 70     # 显示器亮度 70 %
brightness-plus dim 40     # 变暗 40 %
brightness-plus boost 25   # 提亮 25 %
brightness-plus monitor 2  # 选择显示器（1..N）
brightness-plus reset      # 全部恢复默认
brightness-plus powerdevil # 重启 PowerDevil
brightness-plus show       # 打开窗口
brightness-plus quit       # 退出
```

## 工作原理

* **显示器亮度** 通过 `ddcutil --display N setvcp 10 V` 写入，并用 `getvcp 10` 校验；失败时重试，再退回到 `kscreen-doctor`。
* **显示器匹配**：KWin 的输出（`kscreen-doctor -j`）按 DRM 连接器与 DDC 显示器关联（`card1-HDMI-A-1` → `HDMI-A-1`）。每个显示器都有自己的 DDC 编号和独立的变暗图层。
* **变暗/提亮** — 一个位于 `overlay` 层的 Wayland 全屏窗口，使用 `zwlr_layer_shell_v1`。启用了 `Qt.WindowTransparentForInput`，输入区域留空，因此不会拦截点击。为实现半透明，在创建窗口前调用 `QQuickWindow.setDefaultAlphaBuffer(True)`。
* **托盘** — 通过 `libayatana-appindicator` 的 StatusNotifierItem：Qt 自带的 `QSystemTrayIcon` 在 Wayland 的 Plasma 中不会注册。

## 限制

* 仅支持 Wayland 和 KDE Plasma 6（使用 `org.kde.layershell`）。
* DDC/CI 的质量和可用性取决于显示器、线缆和接口。
* 软件提亮会抬高黑位，因此对比度会略有下降 — 这是该方案的物理限制。
* 多显示器模式只在单屏上测试过：第二台显示器坏了，因此无法验证两台显示器同时工作。代码支持多显示器，但未经测试。 Помянем.

## 卸载

```bash
./uninstall.sh
```

## 许可证

MIT — 参见 [LICENSE](LICENSE)。
