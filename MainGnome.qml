import QtQuick
import QtQuick.Layouts
import QtQuick.Controls
import QtQuick.Window

// Компактный GNOME/Adwaita-интерфейс. Загружается, когда выбран режим GNOME
// (вручную или автоматически). KDE-версия остаётся в Main.qml.
ApplicationWindow {
    id: root

    width: 400
    // Высота по содержимому, но не больше экрана — в том числе на HiDPI.
    readonly property int maxWindowHeight: Math.max(
        300, Screen.desktopAvailableHeight - 48)
    height: Math.min(contentLayout.implicitHeight + 24, maxWindowHeight)
    minimumWidth: 400
    maximumWidth: 400
    minimumHeight: Math.min(300, maxWindowHeight)
    maximumHeight: maxWindowHeight
    title: backend.ui.app_title
    color: theme.bg

    property int tabIndex: 0

    // ---------- палитра Adwaita из системной темы ----------
    QtObject {
        id: theme

        readonly property color bg: palette.window
        readonly property color card: palette.base
        readonly property color cardAlt: palette.alternateBase
        readonly property color text: palette.windowText
        readonly property color muted: Qt.rgba(text.r, text.g, text.b, 0.58)
        readonly property color accent: palette.highlight
        readonly property color accentText: palette.highlightedText
        readonly property color border: Qt.rgba(text.r, text.g, text.b, 0.14)
        readonly property color hover: Qt.rgba(text.r, text.g, text.b, 0.07)
        readonly property color pressed: Qt.rgba(text.r, text.g, text.b, 0.12)
        readonly property color track: dark ? "#4a4a4a" : "#d6d6d6"
        readonly property bool dark: (bg.r * 0.299 + bg.g * 0.587 + bg.b * 0.114) < 0.5
        readonly property color warningBg: dark ? "#3a2f12" : "#fff4d6"
        readonly property color warningText: dark ? "#f5c211" : "#8a6100"
        readonly property color warningBorder: dark ? "#5c4a1a" : "#f0d48a"
    }

    // ---------- переиспользуемые контролы ----------

    component AdwSlider: Slider {
        id: control
        property QtObject theme

        implicitHeight: 24

        background: Rectangle {
            x: control.leftPadding
            y: control.topPadding + control.availableHeight / 2 - height / 2
            width: control.availableWidth
            height: 6
            radius: 3
            color: control.theme.track

            Rectangle {
                width: control.visualPosition * parent.width
                height: parent.height
                radius: 3
                color: control.theme.accent
            }
        }

        handle: Rectangle {
            x: control.leftPadding + control.visualPosition
               * (control.availableWidth - width)
            y: control.topPadding + control.availableHeight / 2 - height / 2
            width: 18
            height: 18
            radius: 9
            color: control.theme.dark ? "#fafafa" : "#ffffff"
            border.width: 1
            border.color: control.theme.border
        }
    }

    component AdwButton: Button {
        id: control
        property QtObject theme

        implicitHeight: 30
        padding: 8

        background: Rectangle {
            radius: 7
            color: control.down ? control.theme.pressed
                 : (control.hovered ? control.theme.hover : control.theme.cardAlt)
            border.width: 1
            border.color: control.theme.border

            Behavior on color { ColorAnimation { duration: 100 } }
        }

        contentItem: Label {
            text: control.text
            color: control.theme.text
            font.pointSize: 9
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter
            elide: Text.ElideRight
        }
    }

    component AdwComboBox: ComboBox {
        id: control
        property QtObject theme

        implicitHeight: 34
        font.pointSize: 9

        background: Rectangle {
            radius: 7
            color: control.pressed ? control.theme.pressed
                 : (control.hovered ? control.theme.hover : control.theme.cardAlt)
            border.width: 1
            border.color: control.theme.border

            Behavior on color { ColorAnimation { duration: 100 } }
        }

        contentItem: Label {
            leftPadding: 10
            rightPadding: 26
            text: control.displayText
            color: control.theme.text
            font.pointSize: 9
            verticalAlignment: Text.AlignVCenter
            elide: Text.ElideRight
        }

        indicator: Label {
            x: control.width - width - 10
            y: control.topPadding + (control.availableHeight - height) / 2
            text: "⌄"
            color: control.theme.muted
            font.pointSize: 11
        }

        // Попап рисуем сами: иначе в тёмной теме он может остаться
        // светлым, и светлый текст делегатов становится невидимым.
        // Fusion не задаёт y попапа, поэтому он открывался поверх поля.
        popup.y: control.height

        // Не выпускаем список за нижний край окна: он прокручивается.
        popup.height: Math.min(
            (control.popup.contentItem
                ? control.popup.contentItem.implicitHeight : 0) + 8,
            Math.max(140, control.Window.height
                - control.mapToItem(null, 0, control.height).y - 16))

        popup.background: Rectangle {
            implicitWidth: control.width
            radius: 8
            color: control.theme.card
            border.width: 1
            border.color: control.theme.border
        }

        popup.padding: 4

        delegate: ItemDelegate {
            id: item

            width: control.width
            implicitHeight: 30
            text: control.textAt(index)
            highlighted: control.highlightedIndex === index

            contentItem: Label {
                text: item.text
                color: control.theme.text
                font.pointSize: 9
                leftPadding: 10
                rightPadding: 10
                verticalAlignment: Text.AlignVCenter
                elide: Text.ElideRight
            }

            background: Rectangle {
                radius: 6
                color: item.highlighted ? control.theme.hover : "transparent"
            }
        }
    }

    // ---------- содержимое окна ----------
    ColumnLayout {
        id: contentLayout
        anchors.fill: parent
        anchors.margins: 12
        spacing: 10

        // Монитор. Название приложения уже показывает заголовок окна GNOME,
        // поэтому второй большой заголовок внутри не дублируем.
        AdwComboBox {
            id: monitorCombo
            Layout.fillWidth: true
            theme: theme
            model: backend.monitors
            onActivated: backend.selectMonitor(currentIndex)

            // Модель может наполниться уже после загрузки QML.
            // Тогда currentIndex остаётся -1, и поле выглядит пустым.
            Component.onCompleted: {
                if (count > 0)
                    currentIndex = Math.max(0, backend.monitorIndex)
            }
            onCountChanged: {
                if (count > 0 && currentIndex < 0)
                    currentIndex = Math.max(0, backend.monitorIndex)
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

        // Переключатель вкладок в стиле GtkStackSwitcher.
        Rectangle {
            Layout.fillWidth: true
            implicitHeight: 34
            radius: 9
            color: theme.cardAlt
            border.width: 1
            border.color: theme.border

            RowLayout {
                anchors.fill: parent
                anchors.margins: 3
                spacing: 3

                Item {
                    Layout.fillWidth: true
                    Layout.fillHeight: true

                    Rectangle {
                        anchors.fill: parent
                        radius: 7
                        color: root.tabIndex === 0 ? theme.card : "transparent"
                        border.width: root.tabIndex === 0 ? 1 : 0
                        border.color: theme.border

                        Behavior on color { ColorAnimation { duration: 120 } }
                    }

                    Label {
                        anchors.centerIn: parent
                        text: backend.ui.tab_controls
                        color: root.tabIndex === 0 ? theme.text : theme.muted
                        font.pointSize: 9
                        font.bold: root.tabIndex === 0
                    }

                    MouseArea {
                        anchors.fill: parent
                        cursorShape: Qt.PointingHandCursor
                        onClicked: root.tabIndex = 0
                    }
                }

                Item {
                    Layout.fillWidth: true
                    Layout.fillHeight: true

                    Rectangle {
                        anchors.fill: parent
                        radius: 7
                        color: root.tabIndex === 1 ? theme.card : "transparent"
                        border.width: root.tabIndex === 1 ? 1 : 0
                        border.color: theme.border

                        Behavior on color { ColorAnimation { duration: 120 } }
                    }

                    Label {
                        anchors.centerIn: parent
                        text: backend.ui.tab_settings
                        color: root.tabIndex === 1 ? theme.text : theme.muted
                        font.pointSize: 9
                        font.bold: root.tabIndex === 1
                    }

                    MouseArea {
                        anchors.fill: parent
                        cursorShape: Qt.PointingHandCursor
                        onClicked: root.tabIndex = 1
                    }
                }
            }
        }

        StackLayout {
            Layout.fillWidth: true
            // Высота окна следует за текущей вкладкой, без пустот.
            Layout.preferredHeight: root.tabIndex === 0
                ? controlsTab.implicitHeight : settingsTab.implicitHeight
            currentIndex: root.tabIndex

            // ---------- вкладка «Управление» ----------
            ColumnLayout {
                id: controlsTab
                Layout.fillWidth: true
                spacing: 8

                Rectangle {
                    Layout.fillWidth: true
                    radius: 10
                    color: theme.card
                    border.width: 1
                    border.color: theme.border
                    implicitHeight: controlsLayout.implicitHeight + 20

                    ColumnLayout {
                        id: controlsLayout
                        anchors.fill: parent
                        anchors.margins: 10
                        spacing: 6

                        RowLayout {
                            Layout.fillWidth: true
                            Label {
                                text: backend.ui.brightness
                                color: theme.text
                                font.pointSize: 10
                                font.bold: true
                            }
                            Item { Layout.fillWidth: true }
                            Label {
                                text: backend.hw + "%"
                                color: theme.text
                                font.pointSize: 10
                                font.bold: true
                            }
                        }

                        AdwSlider {
                            id: hwSlider
                            Layout.fillWidth: true
                            theme: theme
                            from: 0
                            to: 100
                            stepSize: 1
                            value: backend.hw
                            onMoved: backend.setHw(Math.round(value))

                            Connections {
                                target: backend
                                function onHwChanged() {
                                    if (!hwSlider.pressed)
                                        hwSlider.value = backend.hw
                                }
                            }
                        }

                        Rectangle {
                            Layout.fillWidth: true
                            height: 1
                            color: theme.border
                        }

                        RowLayout {
                            Layout.fillWidth: true
                            Label {
                                text: backend.ui.dim
                                color: theme.text
                                font.pointSize: 10
                                font.bold: true
                            }
                            Item { Layout.fillWidth: true }
                            Label {
                                text: backend.dim + "%"
                                color: theme.text
                                font.pointSize: 10
                                font.bold: true
                            }
                        }

                        AdwSlider {
                            id: dimSlider
                            Layout.fillWidth: true
                            theme: theme
                            from: 0
                            to: 90
                            stepSize: 1
                            value: backend.dim
                            onMoved: backend.setDim(Math.round(value))

                            Connections {
                                target: backend
                                function onDimChanged() {
                                    if (!dimSlider.pressed)
                                        dimSlider.value = backend.dim
                                }
                            }
                        }

                        Label {
                            Layout.fillWidth: true
                            text: backend.ui.dim_hint
                            color: theme.muted
                            font.pointSize: 8
                            wrapMode: Text.WordWrap
                        }

                        Rectangle {
                            Layout.fillWidth: true
                            height: 1
                            color: theme.border
                        }

                        RowLayout {
                            Layout.fillWidth: true
                            Label {
                                text: backend.ui.contrast
                                color: theme.text
                                font.pointSize: 10
                                font.bold: true
                            }
                            Item { Layout.fillWidth: true }
                            Label {
                                text: backend.contrast + "%"
                                color: theme.text
                                font.pointSize: 10
                                font.bold: true
                            }
                        }

                        AdwSlider {
                            id: contrastSlider
                            Layout.fillWidth: true
                            theme: theme
                            from: 0
                            to: 100
                            stepSize: 1
                            value: backend.contrast
                            onMoved: backend.setContrast(Math.round(value))

                            Connections {
                                target: backend
                                function onContrastChanged() {
                                    if (!contrastSlider.pressed)
                                        contrastSlider.value = backend.contrast
                                }
                            }
                        }

                        Label {
                            Layout.fillWidth: true
                            text: backend.ui.contrast_hint
                            color: theme.muted
                            font.pointSize: 8
                            wrapMode: Text.WordWrap
                        }

                        // Предупреждение о контрасте — компактно, внутри карточки.
                        RowLayout {
                            Layout.fillWidth: true
                            spacing: 6

                            Label {
                                text: "⚠"
                                color: theme.warningText
                                font.pointSize: 10
                            }

                            Label {
                                Layout.fillWidth: true
                                text: backend.ui.contrast_warning
                                color: theme.warningText
                                font.pointSize: 8
                                wrapMode: Text.WordWrap
                            }
                        }
                    }
                }

                RowLayout {
                    Layout.fillWidth: true
                    spacing: 8

                    AdwButton {
                        text: backend.ui.reset
                        theme: theme
                        onClicked: backend.reset()
                    }

                    Item { Layout.fillWidth: true }

                    Label {
                        text: backend.status
                        color: theme.muted
                        font.pointSize: 8
                        elide: Text.ElideRight
                        Layout.maximumWidth: 220
                    }
                }
            }

            // ---------- вкладка «Настройки» ----------
            ColumnLayout {
                id: settingsTab
                Layout.fillWidth: true
                spacing: 8

                Rectangle {
                    Layout.fillWidth: true
                    radius: 10
                    color: theme.card
                    border.width: 1
                    border.color: theme.border
                    implicitHeight: generalLayout.implicitHeight + 20

                    ColumnLayout {
                        id: generalLayout
                        anchors.fill: parent
                        anchors.margins: 10
                        spacing: 5

                        Label {
                            text: backend.ui.language
                            color: theme.text
                            font.pointSize: 10
                            font.bold: true
                        }

                        AdwComboBox {
                            id: languageCombo
                            Layout.fillWidth: true
                            theme: theme
                            model: backend.languageNames
                            Component.onCompleted: currentIndex = backend.languageIndex
                            onCountChanged: {
                                if (count > 0 && currentIndex < 0)
                                    currentIndex = backend.languageIndex
                            }
                            onActivated: backend.setLanguage(
                                backend.languageCodes[currentIndex])

                            Connections {
                                target: backend
                                function onLanguageChanged() {
                                    languageCombo.currentIndex = backend.languageIndex
                                }
                            }
                        }

                        Rectangle {
                            Layout.fillWidth: true
                            height: 1
                            color: theme.border
                            Layout.topMargin: 3
                            Layout.bottomMargin: 3
                        }

                        Label {
                            text: backend.ui.desktop_mode
                            color: theme.text
                            font.pointSize: 10
                            font.bold: true
                        }

                        AdwComboBox {
                            id: modeCombo
                            Layout.fillWidth: true
                            theme: theme
                            model: [
                                backend.ui.mode_auto,
                                backend.ui.mode_kde,
                                backend.ui.mode_gnome
                            ]
                            Component.onCompleted: currentIndex = backend.desktopModeIndex
                            onCountChanged: {
                                if (count > 0 && currentIndex < 0)
                                    currentIndex = backend.desktopModeIndex
                            }
                            onActivated: backend.setDesktopMode(
                                ["auto", "kde", "gnome"][currentIndex])

                            Connections {
                                target: backend
                                function onDesktopModeChanged() {
                                    modeCombo.currentIndex = backend.desktopModeIndex
                                }
                            }
                        }

                        Label {
                            Layout.fillWidth: true
                            text: backend.ui.mode_hint
                            color: theme.muted
                            font.pointSize: 8
                            wrapMode: Text.WordWrap
                        }
                    }
                }

                Rectangle {
                    Layout.fillWidth: true
                    radius: 10
                    color: theme.card
                    border.width: 1
                    border.color: theme.border
                    implicitHeight: actionsLayout.implicitHeight + 20

                    ColumnLayout {
                        id: actionsLayout
                        anchors.fill: parent
                        anchors.margins: 10
                        spacing: 6

                        AdwButton {
                            Layout.fillWidth: true
                            text: backend.ui.restart_app
                            theme: theme
                            onClicked: backend.restartApp()
                        }

                        Rectangle {
                            Layout.fillWidth: true
                            height: 1
                            color: theme.border
                        }

                        RowLayout {
                            Layout.fillWidth: true
                            spacing: 8

                            Label {
                                Layout.fillWidth: true
                                text: backend.ui.autostart
                                color: theme.text
                                font.pointSize: 9
                            }

                            // Adwaita-переключатель.
                            Item {
                                Layout.preferredWidth: 36
                                Layout.preferredHeight: 20

                                Rectangle {
                                    anchors.fill: parent
                                    radius: 10
                                    color: backend.autostart ? theme.accent : theme.track

                                    Behavior on color { ColorAnimation { duration: 120 } }

                                    Rectangle {
                                        x: backend.autostart ? parent.width - width - 2 : 2
                                        y: 2
                                        width: 16
                                        height: 16
                                        radius: 8
                                        color: "#ffffff"

                                        Behavior on x { NumberAnimation { duration: 120 } }
                                    }
                                }

                                MouseArea {
                                    anchors.fill: parent
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: backend.setAutostart(!backend.autostart)
                                }
                            }
                        }

                        Rectangle {
                            Layout.fillWidth: true
                            height: 1
                            color: theme.border
                        }

                        AdwButton {
                            Layout.fillWidth: true
                            visible: backend.isKde
                            text: backend.ui.restart_powerdevil
                            theme: theme
                            onClicked: backend.restartPowerDevil()
                        }

                        Label {
                            Layout.fillWidth: true
                            visible: backend.isKde
                            text: backend.ui.powerdevil_hint
                            color: theme.muted
                            font.pointSize: 8
                            wrapMode: Text.WordWrap
                        }

                        AdwButton {
                            Layout.fillWidth: true
                            visible: backend.isGnome
                            text: backend.ui.refresh_monitors
                            theme: theme
                            onClicked: backend.refresh()
                        }

                        Label {
                            Layout.fillWidth: true
                            visible: backend.isGnome && !backend.ddcAvailable
                            text: backend.ui.ddc_hint
                            color: theme.muted
                            font.pointSize: 8
                            wrapMode: Text.WordWrap
                        }
                    }
                }

                Label {
                    Layout.fillWidth: true
                    text: backend.ui.version.replace("{version}", backend.version)
                    color: theme.muted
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
