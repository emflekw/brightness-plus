import QtQuick
import QtQuick.Layouts
import QtQuick.Controls

// Кроссплатформенный интерфейс без обязательной зависимости от Kirigami:
// приложение должно запускаться и в KDE Plasma, и в GNOME.
ApplicationWindow {
    id: root

    width: 400
    height: 640
    minimumWidth: 400
    maximumWidth: 400
    minimumHeight: 640
    maximumHeight: 640
    title: "Яркость+"
    color: palette.window

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 16

        RowLayout {
            Layout.fillWidth: true
            spacing: 12

            Item {
                Layout.preferredWidth: 42
                Layout.preferredHeight: 42

                Image {
                    id: logo
                    anchors.fill: parent
                    source: "brightness-plus.svg"
                    sourceSize.width: 42
                    sourceSize.height: 42
                    fillMode: Image.PreserveAspectFit
                    visible: status === Image.Ready
                }

                Label {
                    anchors.centerIn: parent
                    text: "☀"
                    font.pointSize: 22
                    visible: logo.status !== Image.Ready
                }
            }

            ColumnLayout {
                Layout.fillWidth: true
                spacing: 2

                Label {
                    text: "Яркость+"
                    font.bold: true
                    font.pointSize: 14
                }

                ComboBox {
                    id: monitorCombo
                    Layout.fillWidth: true
                    model: backend.monitors
                    onActivated: backend.selectMonitor(currentIndex)
                }

                Connections {
                    target: backend
                    function onMonitorIndexChanged() {
                        monitorCombo.currentIndex = backend.monitorIndex
                    }
                    function onMonitorsChanged() {
                        monitorCombo.currentIndex = backend.monitorIndex
                    }
                }
            }
        }

        ColumnLayout {
            Layout.fillWidth: true
            spacing: 4

            RowLayout {
                Layout.fillWidth: true
                Label { text: "Яркость монитора" }
                Item { Layout.fillWidth: true }
                Label {
                    text: backend.hw + "%"
                    font.bold: true
                }
            }

            Slider {
                id: hwSlider
                Layout.fillWidth: true
                from: 0
                to: 100
                stepSize: 1
                value: backend.hw
                onMoved: backend.setHw(Math.round(value))
            }

            Connections {
                target: backend
                function onHwChanged() {
                    if (!hwSlider.pressed)
                        hwSlider.value = backend.hw
                }
            }
        }

        ColumnLayout {
            Layout.fillWidth: true
            spacing: 4

            RowLayout {
                Layout.fillWidth: true
                Label { text: "Доп. затемнение" }
                Item { Layout.fillWidth: true }
                Label {
                    text: backend.dim + "%"
                    font.bold: true
                }
            }

            Slider {
                id: dimSlider
                Layout.fillWidth: true
                from: 0
                to: 90
                stepSize: 1
                value: backend.dim
                onMoved: backend.setDim(Math.round(value))
            }

            Connections {
                target: backend
                function onDimChanged() {
                    if (!dimSlider.pressed)
                        dimSlider.value = backend.dim
                }
            }

            Label {
                Layout.fillWidth: true
                text: "Затемняет сильнее, чем минимальная яркость монитора."
                opacity: 0.55
                font.pointSize: 8
                wrapMode: Text.WordWrap
            }
        }

        ColumnLayout {
            Layout.fillWidth: true
            spacing: 4

            RowLayout {
                Layout.fillWidth: true
                Label { text: "Контрастность" }
                Item { Layout.fillWidth: true }
                Label {
                    text: backend.contrast + "%"
                    font.bold: true
                }
            }

            Slider {
                id: contrastSlider
                Layout.fillWidth: true
                from: 0
                to: 100
                stepSize: 1
                value: backend.contrast
                onMoved: backend.setContrast(Math.round(value))
            }

            Connections {
                target: backend
                function onContrastChanged() {
                    if (!contrastSlider.pressed)
                        contrastSlider.value = backend.contrast
                }
            }

            Label {
                Layout.fillWidth: true
                text: "Внешний монитор — DDC/CI (VCP 12), встроенный — программная ICC-кривая. «Сброс» возвращает исходный контраст."
                opacity: 0.55
                font.pointSize: 8
                wrapMode: Text.WordWrap
            }
        }

        Item { Layout.fillHeight: true }

        RowLayout {
            Layout.fillWidth: true
            spacing: 8

            Button {
                text: "Сброс"
                onClicked: backend.reset()
            }

            Item { Layout.fillWidth: true }

            Label {
                text: backend.status
                opacity: 0.55
                font.pointSize: 8
                elide: Text.ElideRight
                Layout.maximumWidth: 240
            }
        }

        CheckBox {
            id: autostartCheck
            Layout.fillWidth: true
            text: "Автозапуск при входе в систему"
            checked: backend.autostart
            onToggled: backend.setAutostart(checked)

            Connections {
                target: backend
                function onAutostartChanged() {
                    autostartCheck.checked = backend.autostart
                }
            }
        }

        Button {
            visible: backend.isKde
            Layout.fillWidth: true
            text: "Перезапустить PowerDevil"
            icon.name: "view-refresh"
            onClicked: backend.restartPowerDevil()
        }

        Label {
            visible: backend.isKde
            Layout.fillWidth: true
            text: "Если яркость «залипла» или KDE её сбросил: systemctl --user restart plasma-powerdevil.service"
            opacity: 0.55
            font.pointSize: 8
            wrapMode: Text.WordWrap
        }

        Button {
            visible: backend.isGnome
            Layout.fillWidth: true
            text: "Обновить список мониторов"
            icon.name: "view-refresh"
            onClicked: backend.refresh()
        }

        Label {
            visible: backend.isGnome && !backend.ddcAvailable
            Layout.fillWidth: true
            text: "Для яркости внешних мониторов установите ddcutil: sudo pacman -S ddcutil (Arch/CachyOS) или sudo apt install ddcutil (Debian/Ubuntu)."
            opacity: 0.55
            font.pointSize: 8
            wrapMode: Text.WordWrap
        }
    }

    onClosing: (close) => {
        if (backend.trayAvailable && !backend.allowClose) {
            close.accepted = false
            backend.hideWindow()
        }
    }
}
