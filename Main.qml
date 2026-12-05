import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as Controls
import org.kde.kirigami as Kirigami

Kirigami.ApplicationWindow {
    id: root

    width: 400
    height: 620
    minimumWidth: 400
    maximumWidth: 400
    minimumHeight: 620
    maximumHeight: 620
    title: "Яркость+"

    pageStack.initialPage: Kirigami.Page {
        padding: Kirigami.Units.largeSpacing

        ColumnLayout {
            anchors.fill: parent
            spacing: Kirigami.Units.largeSpacing

            RowLayout {
                Layout.fillWidth: true
                spacing: Kirigami.Units.largeSpacing

                Kirigami.Icon {
                    source: "brightness-plus"
                    Layout.preferredWidth: 42
                    Layout.preferredHeight: 42
                }

                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 2

                    Controls.Label {
                        text: "Яркость+"
                        font.bold: true
                        font.pointSize: 14
                    }

                    Controls.ComboBox {
                        id: monitorCombo
                        Layout.fillWidth: true
                        model: backend.monitors
                        currentIndex: backend.monitorIndex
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
                spacing: Kirigami.Units.smallSpacing

                RowLayout {
                    Layout.fillWidth: true
                    Controls.Label { text: "Яркость монитора" }
                    Item { Layout.fillWidth: true }
                    Controls.Label {
                        text: backend.hw + "%"
                        font.bold: true
                    }
                }

                Controls.Slider {
                    id: hwSlider
                    Layout.fillWidth: true
                    from: 0
                    to: 100
                    stepSize: 1
                    property bool syncing: false

                    function pull() {
                        syncing = true
                        value = backend.hw
                        syncing = false
                    }

                    Component.onCompleted: pull()
                    onMoved: if (!syncing) backend.setHw(Math.round(value))
                }

                Connections {
                    target: backend
                    function onHwChanged() {
                        if (!hwSlider.pressed)
                            hwSlider.pull()
                    }
                }
            }

            ColumnLayout {
                Layout.fillWidth: true
                spacing: Kirigami.Units.smallSpacing

                RowLayout {
                    Layout.fillWidth: true
                    Controls.Label { text: "Доп. затемнение" }
                    Item { Layout.fillWidth: true }
                    Controls.Label {
                        text: backend.dim + "%"
                        font.bold: true
                    }
                }

                Controls.Slider {
                    id: dimSlider
                    Layout.fillWidth: true
                    from: 0
                    to: 90
                    stepSize: 1
                    property bool syncing: false

                    function pull() {
                        syncing = true
                        value = backend.dim
                        syncing = false
                    }

                    Component.onCompleted: pull()
                    onMoved: if (!syncing) backend.setDim(Math.round(value))
                }

                Connections {
                    target: backend
                    function onDimChanged() {
                        if (!dimSlider.pressed)
                            dimSlider.pull()
                    }
                }

                Controls.Label {
                    Layout.fillWidth: true
                    text: "Затемняет сильнее, чем минимальная яркость монитора — то, чего не умеет KDE."
                    opacity: 0.55
                    font.pointSize: 8
                    wrapMode: Text.WordWrap
                }
            }

            ColumnLayout {
                Layout.fillWidth: true
                spacing: Kirigami.Units.smallSpacing

                RowLayout {
                    Layout.fillWidth: true
                    Controls.Label { text: "Контрастность" }
                    Item { Layout.fillWidth: true }
                    Controls.Label {
                        text: backend.contrast + "%"
                        font.bold: true
                    }
                }

                Controls.Slider {
                    id: contrastSlider
                    Layout.fillWidth: true
                    from: 0
                    to: 100
                    stepSize: 1
                    property bool syncing: false

                    function pull() {
                        syncing = true
                        value = backend.contrast
                        syncing = false
                    }

                    Component.onCompleted: pull()
                    onMoved: if (!syncing) backend.setContrast(Math.round(value))
                }

                Connections {
                    target: backend
                    function onContrastChanged() {
                        if (!contrastSlider.pressed)
                            contrastSlider.pull()
                    }
                }

                Controls.Label {
                    Layout.fillWidth: true
                    text: "Внешний монитор — DDC/CI (VCP 12), ноутбук и экраны без DDC/CI — программная ICC-кривая. «Сброс» возвращает контраст, с которым монитор запускался."
                    opacity: 0.55
                    font.pointSize: 8
                    wrapMode: Text.WordWrap
                }
            }

            Item { Layout.fillHeight: true }

            RowLayout {
                Layout.fillWidth: true
                spacing: Kirigami.Units.smallSpacing

                Controls.Button {
                    text: "Сброс"
                    onClicked: backend.reset()
                }

                Item { Layout.fillWidth: true }

                Controls.Label {
                    text: backend.status
                    opacity: 0.55
                    font.pointSize: 8
                }
            }

            Controls.CheckBox {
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

            Controls.Button {
                Layout.fillWidth: true
                text: "Перезапустить PowerDevil"
                icon.name: "view-refresh"
                onClicked: backend.restartPowerDevil()
            }

            Controls.Label {
                Layout.fillWidth: true
                text: "Если яркость «залипла» или KDE её сбросил: systemctl --user restart plasma-powerdevil.service"
                opacity: 0.55
                font.pointSize: 8
                wrapMode: Text.WordWrap
            }
        }
    }

    onClosing: (close) => {
        if (backend.trayAvailable && !backend.allowClose) {
            close.accepted = false
            backend.hideWindow()
        }
    }
}
