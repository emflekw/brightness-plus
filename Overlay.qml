import QtQuick
import QtQuick.Window
import org.kde.layershell as LS

// Полноэкранный, полностью «прозрачный» для ввода слой поверх всех окон.
// Управляется из Python: dimOpacity/boostOpacity (0..1) и visible.
Window {
    id: root

    property real dimOpacity: 0.0
    property real boostOpacity: 0.0

    // flags обязаны быть заданы до visible, иначе Qt может не установить
    // пустой input region и слой начнёт перехватывать клики.
    flags: Qt.WindowTransparentForInput | Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus
    visible: false
    color: "transparent"

    LS.Window.layer: LS.Window.LayerOverlay
    LS.Window.anchors: LS.Window.AnchorTop | LS.Window.AnchorBottom | LS.Window.AnchorLeft | LS.Window.AnchorRight
    LS.Window.keyboardInteractivity: LS.Window.KeyboardInteractivityNone
    LS.Window.exclusionZone: -1
    LS.Window.wantsToBeOnActiveScreen: false

    Rectangle {
        anchors.fill: parent
        color: "black"
        opacity: root.dimOpacity
    }

    Rectangle {
        anchors.fill: parent
        color: "white"
        opacity: root.boostOpacity
    }
}
