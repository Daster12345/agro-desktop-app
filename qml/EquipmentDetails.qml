import QtQuick
import QtQuick.Controls
import QtQuick.Layouts


Dialog {
    id: details

    property var equipmentData: ({})

    parent: Overlay.overlay
    width: Math.min(580, parent ? parent.width - 40 : 580)
    height: Math.min(610, parent ? parent.height - 40 : 610)
    x: Math.round((parent.width - width) / 2)
    y: Math.round((parent.height - height) / 2)
    title: "Карточка техники"
    modal: true
    padding: 20
    standardButtons: Dialog.Close

    function textValue(name, fallback) {
        var value = equipmentData[name]
        return value === undefined || value === "" ? fallback : value
    }

    function openFor(data) {
        equipmentData = data
        open()
    }

    contentItem: ScrollView {
        id: detailsScroll
        clip: true
        contentWidth: availableWidth

        ColumnLayout {
            width: detailsScroll.availableWidth
            spacing: 16

            Label {
                text: details.textValue("name", "Без названия")
                color: "#17211b"
                font.pixelSize: 23
                font.bold: true
            }

            Label {
                text: details.textValue("category", "Категория не указана")
                      + " | "
                      + details.textValue("inventoryNumber", "Нет номера")
                color: "#52635a"
                font.pixelSize: 14
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: informationGrid.implicitHeight + 30
                color: "#f7faf8"
                radius: 8
                border.color: "#dfe7e2"

                GridLayout {
                    id: informationGrid
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.top: parent.top
                    anchors.margins: 15
                    columns: 2
                    columnSpacing: 25
                    rowSpacing: 13

                    Label { text: "Год выпуска"; color: "#66756c" }
                    Label {
                        text: details.textValue("year", "—")
                        color: "#17211b"
                        font.bold: true
                    }

                    Label { text: "Статус"; color: "#66756c" }
                    Label {
                        text: details.textValue("status", "—")
                        color: "#17211b"
                        font.bold: true
                    }

                    Label { text: "Местоположение"; color: "#66756c" }
                    Label {
                        text: details.textValue("location", "Не указано")
                        color: "#17211b"
                        wrapMode: Text.WordWrap
                        Layout.fillWidth: true
                    }

                    Label { text: "Ответственный"; color: "#66756c" }
                    Label {
                        text: details.textValue("responsible", "Не указан")
                        color: "#17211b"
                        wrapMode: Text.WordWrap
                        Layout.fillWidth: true
                    }

                    Label { text: "Текущие моточасы"; color: "#66756c" }
                    Label {
                        text: details.textValue("currentHours", 0) + " м/ч"
                        color: "#17211b"
                        font.bold: true
                    }

                    Label { text: "Интервал ТО"; color: "#66756c" }
                    Label {
                        text: details.textValue("serviceInterval", 0) + " м/ч"
                        color: "#17211b"
                        font.bold: true
                    }

                    Label { text: "Активность"; color: "#66756c" }
                    Label {
                        text: details.equipmentData.active ? "Используется" : "Не используется"
                        color: "#17211b"
                        font.bold: true
                    }
                }
            }

            Label {
                text: "Техническое состояние"
                color: "#17211b"
                font.pixelSize: 16
                font.bold: true
            }

            RowLayout {
                Layout.fillWidth: true

                ProgressBar {
                    from: 0
                    to: 100
                    value: Number(details.textValue("condition", 0))
                    Layout.fillWidth: true
                }

                Label {
                    text: details.textValue("condition", 0) + " %"
                    color: "#17211b"
                    font.bold: true
                    Layout.preferredWidth: 50
                }
            }

            Item {
                Layout.fillHeight: true
            }
        }
    }
}
