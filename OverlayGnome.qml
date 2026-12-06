import QtQuick
import QtQuick.Window

// Полноэкранное, полностью «прозрачное» для ввода окно для GNOME/Mutter.
// Mutter не поддерживает zwlr_layer_shell, поэтому затемнение делается
// обычным полноэкранным окном без рамки. Управляется из Python:
// dimOpacity (0..1) и showFullScreen()/hide().
Window {
    id: root

    property real dimOpacity: 0.0

    // flags обязаны быть заданы до visible, иначе Qt может не установить
    // пустой input region и окно начнёт перехватывать клики.
    flags: Qt.WindowTransparentForInput | Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus
    visible: false
    color: "transparent"
    title: "Brightness+ dim"
    width: Screen.width
    height: Screen.height

    Rectangle {
        anchors.fill: parent
        color: "black"
        opacity: root.dimOpacity
    }
}
