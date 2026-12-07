# Brightness+ (Яркость+)

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · **Português (Brasil)** · [Русский](README.ru.md) · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> Feito por diversão e vibe-codado com **DeepSeek V4.1 Flash**. Não leve muito a sério 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

Um utilitário de brilho leve para **KDE Plasma 6 & GNOME / Wayland** com três modos:

* **brilho do monitor** — 0–100 %: DDC/CI para monitores externos, KWin ou o backlight (`/sys/class/backlight`, `brightnessctl`) para notebooks;
* **escurecimento adicional** — uma camada preta de 0–90 % sobre todas as janelas: dá para ficar **abaixo do mínimo do hardware**;
* **contraste** — 0–100 %: DDC/CI (VCP 12) para monitores externos e uma curva ICC por software via KWin para notebooks e telas sem DDC/CI.

As configurações são por monitor: escolha um na lista da janela.

A camada é desenhada via `zwlr_layer_shell_v1` (`LayerOverlay`), é totalmente transparente ao mouse e ao teclado e aparece sobre janelas normais e em tela cheia. O KDE a desenha sem capturar entrada, então os cliques passam.

![Captura de tela](docs/screenshot.png)

![Modo GNOME](docs/screenshot-gnome.png)

## Recursos

* Controles de brilho do monitor, contraste e escurecimento, botão «Redefinir» e indicador do backend ativo (DDC/CI, KWin ou Backlight).
* Vários monitores: cada um tem seu próprio brilho, contraste e escurecimento; escolha o monitor na janela.
* Botão «Reiniciar o PowerDevil» — se o brilho «travar» ou o KDE redefini-lo.
* Ícone na bandeja do sistema: «Abrir», «Redefinir», «Sair», com os valores atuais no título.
* Fechar a janela a esconde na bandeja e o aplicativo continua rodando.
* Instância única: iniciar de novo envia o comando ao processo que já está em execução.
* Caixa «Iniciar automaticamente ao entrar» — inicia o aplicativo minimizado na bandeja. A janela tem tamanho fixo e não pode ser maximizada.
* Comandos de CLI — práticos para atalhos de teclado globais.
* Sem root, sem patches no KDE e sem efeitos de fundo do compositor. Em repouso: 0 % de CPU.

## Requisitos

* KDE Plasma 6 ou GNOME, sessão **Wayland** (a camada não funciona no X11);
* `ddcutil` — monitores externos via DDC/CI (obrigatório no GNOME; no KDE, sem ele, KWin e o backlight são usados);
* `brightnessctl` — opcional, para o backlight de notebooks;
* `PySide6` (Qt 6 Quick);
* `colord` — contraste ICC no GNOME;
* módulos QML: `layer-shell-qt` (KDE, opcional), `qqc2-desktop-style` (KDE, opcional);
* para o ícone da bandeja: `libayatana-appindicator`, `python-gobject`, `gtk3` (sem eles o app funciona, mas sem ícone).

Arch Linux:

```bash
sudo pacman -S --needed ddcutil pyside6 colord \
    libayatana-appindicator python-gobject gtk3
# optional on KDE:
sudo pacman -S --needed layer-shell-qt qqc2-desktop-style
```

Debian / Ubuntu (para instalar a partir do código-fonte; o `.deb` instala as dependências automaticamente):

```bash
sudo apt install ddcutil brightnessctl python3-pyside6.qml colord \
    qml6-module-qtquick-controls qml6-module-qtquick-layouts \
    libayatana-appindicator3-1 python3-gi gir1.2-ayatanaappindicator3-0.1
# optional on KDE:
sudo apt install qml6-module-org-kde-layershell
```

Fedora (o `.rpm` instala as dependências automaticamente):

```bash
sudo dnf install ddcutil brightnessctl python3-pyside6 colord \
    libayatana-appindicator-gtk3 python3-gobject gtk3
# optional on KDE:
sudo dnf install layer-shell-qt qqc2-desktop-style
```

Verifique se o monitor responde por DDC/CI:

```bash
ddcutil detect
ddcutil getvcp 10
```

## Instalação

```bash
git clone https://github.com/emflekw/brightness-plus.git
cd brightness-plus
./install.sh
```

O script copia os arquivos para `~/.local/share/brightness-plus`, cria o
comando `~/.local/bin/brightness-plus` e adiciona uma entrada «Яркость+» no
menu de aplicativos. Certifique-se de que `~/.local/bin` esteja no `PATH`.

## Pacotes prontos

Nas [releases](https://github.com/emflekw/brightness-plus/releases) há pacotes já compilados:

* `Brightness_1.2.2_all.deb` — Debian/Ubuntu: `sudo apt install ./Brightness_1.2.2_all.deb`
* `Brightness-1.2.2-1.noarch.rpm` — Fedora/openSUSE: `sudo dnf install ./Brightness-1.2.2-1.noarch.rpm`
* `brightness-plus-1.2.2-1-any.pkg.tar.zst` — Arch Linux: `sudo pacman -U ./brightness-plus-1.2.2-1-any.pkg.tar.zst`
* `Brightness-1.2.2.tar.gz` — arquivo portátil: `tar -xzf Brightness-1.2.2.tar.gz && cd brightness-plus-1.2.2 && ./install.sh`

As somas de verificação estão em `SHA256SUMS`.

## Uso

Abra «Яркость+» pelo menu de aplicativos ou execute:

```bash
brightness-plus
```

* **Monitor** — escolha um monitor na lista; cada um mantém seu próprio brilho, contraste e escurecimento.
* **Brilho do monitor** — DDC/CI para monitor externo, KWin ou backlight para notebook.
* **Contraste** — DDC/CI (VCP 12) para monitor externo, curva ICC por software para notebook. Ao iniciar, o contraste atual é lido e guardado como valor padrão.
* **Escurecimento adicional** — camada preta; mais escuro do que o controle do KDE permite. Não conflita com o contraste.
* **Redefinir** — todos os monitores: brilho 100 %, escurecimento 0 %, contraste de volta ao valor lido ao iniciar.
* **Reiniciar o PowerDevil** — `systemctl --user restart plasma-powerdevil.service`.

Os valores de escurecimento não são salvos entre execuções — ao sair, a tela volta ao normal. O contraste de um monitor externo fica no próprio monitor; o perfil ICC é removido ao sair.

### Atalhos de teclado

«Configurações do sistema → Atalhos → Comando»:

```bash
brightness-plus up 10      # 10 % mais brilho
brightness-plus down 10    # 10 % menos brilho
brightness-plus set 70     # brilho do monitor 70 %
brightness-plus dim 40     # escurecimento 40 %
brightness-plus contrast 70 # contraste 70 %
brightness-plus monitor 2  # escolher monitor (1..N)
brightness-plus reset      # tudo no padrão
brightness-plus powerdevil # reiniciar o PowerDevil
brightness-plus show       # abrir a janela
brightness-plus quit       # sair
```

## Como funciona

* **O brilho** é escrito com `ddcutil --display N setvcp 10 V` e verificado lendo `getvcp 10`; se o barramento estiver ocupado, até três tentativas. Se uma saída não estiver no `ddcutil` (notebook, tela sem DDC/CI), o I2C não é tocado: usa-se `kscreenctl`/`kscreen-doctor` e depois `/sys/class/backlight` ou `brightnessctl`.
* **O contraste** é escrito no VCP 12 para monitores DDC/CI e verificado por leitura. Para notebooks e telas sem DDC/CI, um perfil ICC temporário com a curva de contraste é criado e aplicado via `kscreenctl … set-icc-profile` (equivalente a `kscreen-doctor output.<NAME>.iccProfilePath`); o perfil original é restaurado ao sair.
* **Os monitores** são associados assim: as saídas do KWin (`kscreenctl list-outputs --json`) são ligadas às telas DDC pelo conector DRM (`card1-HDMI-A-1` → `HDMI-A-1`). Cada monitor tem seu próprio número DDC e sua própria camada de escurecimento.
* **Debounce e bloqueio** — o controle tem debounce de 180 ms, todas as chamadas `ddcutil` compartilham um bloqueio e são repetidas quando o barramento está ocupado (conflito com o PowerDevil).
* **Escurecimento** — uma janela Wayland em tela cheia com `zwlr_layer_shell_v1` na camada `overlay`. `Qt.WindowTransparentForInput` está ativado e a região de entrada fica vazia, então a camada não intercepta cliques. Para a semitransparência, `QQuickWindow.setDefaultAlphaBuffer(True)` é chamado antes de criar as janelas.
* **Bandeja** — um StatusNotifierItem via `libayatana-appindicator`: o `QSystemTrayIcon` embutido do Qt não se registra no Wayland no Plasma.

## Limitações

* Apenas Wayland: KDE Plasma 6 ou GNOME.
* No GNOME, o brilho de monitores externos exige `ddcutil`. Sem ele, o escurecimento continua funcionando.
* **O contraste por software pode causar artefatos em alguns monitores.** Em painéis LG e semelhantes, reduzir o contraste pela curva ICC/VCGT pode produzir faixas ou uma imagem lavada; 100% é o valor seguro.
* A qualidade e a disponibilidade do DDC/CI dependem do monitor, do cabo e da porta.
* O contraste por software em notebooks é uma curva ICC: só funciona enquanto o KWin aplica o perfil de cor e não altera o backlight físico do painel. Em telas HDR o comportamento pode ser diferente.
* Testado no Arch Linux / CachyOS com KDE Plasma 6 e GNOME Wayland, incluindo dois monitores. Outras distribuições são compiladas a partir das mesmas fontes, mas não foram testadas pelo autor — uma pessoa com IA não consegue testar fisicamente todas as distribuições.

## Desinstalação

```bash
# da pasta do repositório — ou, se ela não existir mais:
./uninstall.sh
~/.local/share/brightness-plus/uninstall.sh

# pacotes:
sudo apt remove brightness-plus    # Debian / Ubuntu
sudo dnf remove brightness-plus    # Fedora
sudo pacman -R brightness-plus     # Arch Linux
```

## Licença

MIT — veja [LICENSE](LICENSE).
