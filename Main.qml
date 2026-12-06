import QtQuick
import QtQuick.Layouts
import QtQuick.Controls
import QtQuick.Window

// Кроссплатформенный интерфейс без обязательной зависимости от Kirigami:
// приложение должно запускаться и в KDE Plasma, и в GNOME.
ApplicationWindow {
    id: root

    width: 400
    // Высота по содержимому: окно не должно висеть пустым и не должно
    // вылезать за экран на HiDPI (QT_SCALE_FACTOR=2 и т.п.).
    readonly property int maxWindowHeight: Math.max(
        300, Screen.desktopAvailableHeight - 48)
    height: Math.min(contentLayout.implicitHeight + 32, maxWindowHeight)
    minimumWidth: 400
    maximumWidth: 400
    minimumHeight: Math.min(300, maxWindowHeight)
    maximumHeight: maxWindowHeight
    title: backend.ui.app_title
    color: palette.window

    ColumnLayout {
        id: contentLayout
        anchors.fill: parent
        anchors.margins: 16
        spacing: 12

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
                    text: backend.ui.app_title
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

        TabBar {
            id: tabs
            Layout.fillWidth: true

            TabButton { text: backend.ui.tab_controls }
            TabButton { text: backend.ui.tab_settings }
        }

        StackLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            currentIndex: tabs.currentIndex

            // ---------- вкладка «Управление» ----------
            ColumnLayout {
                Layout.fillWidth: true
                spacing: 10

                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 4

                    RowLayout {
                        Layout.fillWidth: true
                        Label { text: backend.ui.brightness }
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
                        Label { text: backend.ui.dim }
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
                        text: backend.ui.dim_hint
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
                        Label { text: backend.ui.contrast }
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
                        text: backend.ui.contrast_hint
                        opacity: 0.55
                        font.pointSize: 8
                        wrapMode: Text.WordWrap
                    }

                    Label {
                        Layout.fillWidth: true
                        text: backend.ui.contrast_warning
                        color: "#c47f00"
                        font.pointSize: 8
                        wrapMode: Text.WordWrap
                    }
                }

                Item { Layout.fillHeight: true }

                RowLayout {
                    Layout.fillWidth: true
                    spacing: 8

                    Button {
                        text: backend.ui.reset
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
            }

            // ---------- вкладка «Настройки» ----------
            ColumnLayout {
                Layout.fillWidth: true
                spacing: 10

                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 2

                    Label {
                        text: backend.ui.language
                        font.bold: true
                    }

                    ComboBox {
                        id: languageCombo
                        Layout.fillWidth: true
                        model: backend.languageNames
                        Component.onCompleted: currentIndex = backend.languageIndex
                        onActivated: backend.setLanguage(backend.languageCodes[currentIndex])
                    }

                    Connections {
                        target: backend
                        function onLanguageChanged() {
                            languageCombo.currentIndex = backend.languageIndex
                        }
                    }
                }

                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 2

                    Label {
                        text: backend.ui.desktop_mode
                        font.bold: true
                    }

                    ComboBox {
                        id: modeCombo
                        Layout.fillWidth: true
                        model: [
                            backend.ui.mode_auto,
                            backend.ui.mode_kde,
                            backend.ui.mode_gnome
                        ]
                        Component.onCompleted: currentIndex = backend.desktopModeIndex
                        onActivated: backend.setDesktopMode(
                            ["auto", "kde", "gnome"][currentIndex]
                        )
                    }

                    Connections {
                        target: backend
                        function onDesktopModeChanged() {
                            modeCombo.currentIndex = backend.desktopModeIndex
                        }
                    }

                    Label {
                        Layout.fillWidth: true
                        text: backend.ui.mode_hint
                        opacity: 0.55
                        font.pointSize: 8
                        wrapMode: Text.WordWrap
                    }
                }

                Button {
                    Layout.fillWidth: true
                    text: backend.ui.restart_app
                    icon.name: "view-refresh"
                    onClicked: backend.restartApp()
                }

                CheckBox {
                    id: autostartCheck
                    Layout.fillWidth: true
                    text: backend.ui.autostart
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
                    text: backend.ui.restart_powerdevil
                    icon.name: "view-refresh"
                    onClicked: backend.restartPowerDevil()
                }

                Label {
                    visible: backend.isKde
                    Layout.fillWidth: true
                    text: backend.ui.powerdevil_hint
                    opacity: 0.55
                    font.pointSize: 8
                    wrapMode: Text.WordWrap
                }

                Button {
                    visible: backend.isGnome
                    Layout.fillWidth: true
                    text: backend.ui.refresh_monitors
                    icon.name: "view-refresh"
                    onClicked: backend.refresh()
                }

                Label {
                    visible: backend.isGnome && !backend.ddcAvailable
                    Layout.fillWidth: true
                    text: backend.ui.ddc_hint
                    opacity: 0.55
                    font.pointSize: 8
                    wrapMode: Text.WordWrap
                }

                Item { Layout.fillHeight: true }

                Label {
                    Layout.fillWidth: true
                    text: backend.ui.version.replace("{version}", backend.version)
                    opacity: 0.55
                    font.pointSize: 8
                    horizontalAlignment: Text.AlignRight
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
