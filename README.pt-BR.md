# Brightness+ (Яркость+)

[English](README.en.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · **Português (Brasil)** · [Русский](README.md) · [Українська](README.uk.md) · [🤡 Рофлянский](README.rofl.md)

> Feito por diversão e vibe-codado com **DeepSeek V4.1 Flash**. Não leve muito a sério 🙂

![vibe coded](https://img.shields.io/badge/vibe--coded-DeepSeek%20V4.1%20Flash-blueviolet)

Um utilitário de brilho leve para **KDE Plasma 6 / Wayland** com três modos:

* **brilho do monitor** — diretamente via DDC/CI, 0–100 % (a mesma faixa do controle do KDE, mas com verificação de escrita);
* **escurecimento adicional** — uma camada preta de 0–90 % sobre todas as janelas: dá para ficar **abaixo do mínimo do hardware**;
* **clareamento adicional** — uma camada branca de 0–50 %: dá para ficar **acima do máximo do hardware** (ao custo de um contraste um pouco menor).

As configurações são por monitor: escolha um na lista da janela.

A camada é desenhada via `zwlr_layer_shell_v1` (`LayerOverlay`), é totalmente transparente ao mouse e ao teclado e aparece sobre janelas normais e em tela cheia. O KDE a desenha sem capturar entrada, então os cliques passam.

![Captura de tela](docs/screenshot.png)

## Recursos

* Controles de brilho do monitor, escurecimento e clareamento, botão «Redefinir» e status do DDC/CI.
* Vários monitores: cada um tem seu próprio brilho, escurecimento e clareamento; escolha o monitor na janela.
* Botão «Reiniciar o PowerDevil» — se o brilho «travar» ou o KDE redefini-lo.
* Ícone na bandeja do sistema: «Abrir», «Redefinir», «Sair», com os valores atuais no título.
* Fechar a janela a esconde na bandeja e o aplicativo continua rodando.
* Instância única: iniciar de novo envia o comando ao processo que já está em execução.
* Caixa «Iniciar automaticamente ao entrar» — inicia o aplicativo minimizado na bandeja. A janela tem tamanho fixo e não pode ser maximizada.
* Comandos de CLI — práticos para atalhos de teclado globais.
* Sem root, sem patches no KDE e sem efeitos de fundo do compositor. Em repouso: 0 % de CPU.

## Requisitos

* KDE Plasma 6, sessão **Wayland** (a camada não funciona no X11);
* `ddcutil` — acesso ao brilho do monitor;
* `PySide6` (Qt 6 Quick);
* módulos QML: `kirigami`, `layer-shell-qt`, `qqc2-desktop-style`;
* para o ícone da bandeja: `libayatana-appindicator`, `python-gobject`, `gtk3` (sem eles o app funciona, mas sem ícone).

Arch Linux:

```bash
sudo pacman -S --needed ddcutil pyside6 kirigami layer-shell-qt \
    qqc2-desktop-style libayatana-appindicator python-gobject gtk3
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

* `Brightness_1.0.0_all.deb` — Debian/Ubuntu: `sudo apt install ./Brightness_1.0.0_all.deb`
* `Brightness-1.0.0-1.noarch.rpm` — Fedora/openSUSE: `sudo dnf install ./Brightness-1.0.0-1.noarch.rpm`
* `brightness-plus-1.0.0-1-any.pkg.tar.zst` — Arch Linux: `sudo pacman -U ./brightness-plus-1.0.0-1-any.pkg.tar.zst`
* `Brightness-1.0.0.tar.gz` — arquivo portátil: `tar -xzf Brightness-1.0.0.tar.gz && cd brightness-plus-1.0.0 && ./install.sh`

As somas de verificação estão em `SHA256SUMS`.

## Uso

Abra «Яркость+» pelo menu de aplicativos ou execute:

```bash
brightness-plus
```

* **Monitor** — escolha um monitor na lista; cada um mantém seu próprio brilho, escurecimento e clareamento.
* **Brilho do monitor** — brilho do hardware via DDC/CI.
* **Escurecimento adicional** — camada preta; mais escuro do que o controle do KDE permite.
* **Clareamento adicional** — camada branca; mais claro que o máximo do hardware. Escurecimento e clareamento são mutuamente exclusivos.
* **Redefinir** — todos os monitores: 100 %, escurecimento e clareamento em 0 %.
* **Reiniciar o PowerDevil** — `systemctl --user restart plasma-powerdevil.service`.

Os valores de escurecimento/clareamento não são salvos entre execuções — ao sair, a tela volta ao normal.

### Atalhos de teclado

«Configurações do sistema → Atalhos → Comando»:

```bash
brightness-plus up 10      # 10 % mais brilho
brightness-plus down 10    # 10 % menos brilho
brightness-plus set 70     # brilho do monitor 70 %
brightness-plus dim 40     # escurecimento 40 %
brightness-plus boost 25   # clareamento 25 %
brightness-plus monitor 2  # escolher monitor (1..N)
brightness-plus reset      # tudo no padrão
brightness-plus powerdevil # reiniciar o PowerDevil
brightness-plus show       # abrir a janela
brightness-plus quit       # sair
```

## Como funciona

* **O brilho do monitor** é escrito com `ddcutil --display N setvcp 10 V` e verificado lendo `getvcp 10`; em caso de falha, tenta de novo e depois usa `kscreen-doctor` como alternativa.
* **Os monitores** são associados assim: as saídas do KWin (`kscreen-doctor -j`) são ligadas às telas DDC pelo conector DRM (`card1-HDMI-A-1` → `HDMI-A-1`). Cada monitor tem seu próprio número DDC e sua própria camada de escurecimento.
* **Escurecimento/clareamento** — uma janela Wayland em tela cheia com `zwlr_layer_shell_v1` na camada `overlay`. `Qt.WindowTransparentForInput` está ativado e a região de entrada fica vazia, então a camada não intercepta cliques. Para a semitransparência, `QQuickWindow.setDefaultAlphaBuffer(True)` é chamado antes de criar as janelas.
* **Bandeja** — um StatusNotifierItem via `libayatana-appindicator`: o `QSystemTrayIcon` embutido do Qt não se registra no Wayland no Plasma.

## Limitações

* Apenas Wayland e KDE Plasma 6 (usa `org.kde.layershell`).
* A qualidade e a disponibilidade do DDC/CI dependem do monitor, do cabo e da porta.
* O clareamento por software eleva o nível de preto, então o contraste cai um pouco — é uma limitação física dessa abordagem.
* O modo multimonitor foi testado apenas em uma tela: o segundo monitor morreu, então não foi possível verificar duas telas ao mesmo tempo. O código suporta vários monitores, mas isso não foi testado. Помянем.

## Desinstalação

```bash
./uninstall.sh
```

## Licença

MIT — veja [LICENSE](LICENSE).
