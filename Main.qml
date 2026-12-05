import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as Controls
import org.kde.kirigami as Kirigami

Kirigami.ApplicationWindow {
    id: root

    width: 400
    height: 470
    minimumWidth: 360
    minimumHeight: 450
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
                    source: "brightness-high"
                    Layout.preferredWidth: 42
                    Layout.preferredHeight: 42
                }

                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 0

                    Controls.Label {
                        text: "Яркость+"
                        font.bold: true
                        font.pointSize: 14
                    }
                    Controls.Label {
                        Layout.fillWidth: true
                        text: backend.monitor.length ? backend.monitor : "Монитор"
                        opacity: 0.65
                        font.pointSize: 9
                        elide: Text.ElideRight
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
                    Component.onCompleted: value = backend.hw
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
                    Component.onCompleted: value = backend.dim
                    onMoved: backend.setDim(Math.round(value))
                }

                Connections {
                    target: backend
                    function onDimChanged() {
                        if (!dimSlider.pressed)
                            dimSlider.value = backend.dim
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
                    Controls.Label { text: "Доп. подсветка" }
                    Item { Layout.fillWidth: true }
                    Controls.Label {
                        text: backend.boost + "%"
                        font.bold: true
                    }
                }

                Controls.Slider {
                    id: boostSlider
                    Layout.fillWidth: true
                    from: 0
                    to: 50
                    stepSize: 1
                    Component.onCompleted: value = backend.boost
                    onMoved: backend.setBoost(Math.round(value))
                }

                Connections {
                    target: backend
                    function onBoostChanged() {
                        if (!boostSlider.pressed)
                            boostSlider.value = backend.boost
                    }
                }

                Controls.Label {
                    Layout.fillWidth: true
                    text: "Поднимает яркость выше максимума монитора; контраст немного снижается. Не сочетается с затемнением."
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
        }
    }

    onClosing: (close) => {
        if (backend.trayAvailable && !backend.allowClose) {
            close.accepted = false
            backend.hideWindow()
        }
    }
}
