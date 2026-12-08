import QtQuick
import QtQuick.Controls
import QtQuick.Layouts


Rectangle {
    id: card

    required property int equipmentId
    required property string name
    required property string category
    required property string inventoryNumber
    required property int year
    required property string status
    required property string location
    required property string responsible
    required property int currentHours
    required property int condition
    required property int serviceInterval
    required property bool active

    signal detailsRequested()
    signal editRequested()
    signal deleteRequested()

    function statusColor() {
        if (status === "Исправна")
            return "#2f855a"
        if (status === "Требует обслуживания")
            return "#d97706"
        if (status === "В ремонте")
            return "#7c3aed"
        return "#64748b"
    }

    height: 174
    color: "#ffffff"
    radius: 10
    border.color: "#dfe7e2"

    RowLayout {
        anchors.fill: parent
        anchors.margins: 18
        spacing: 20

        ColumnLayout {
            Layout.fillWidth: true
            Layout.minimumWidth: 250
            spacing: 7

            RowLayout {
                Layout.fillWidth: true

                Label {
                    text: card.name
                    color: "#17211b"
                    font.pixelSize: 18
                    font.bold: true
                    elide: Text.ElideRight
                    Layout.fillWidth: true
                }

                Label {
                    visible: !card.active
                    text: "Неактивна"
                    color: "#64748b"
                    font.pixelSize: 12
                    font.bold: true
                }

                Rectangle {
                    Layout.preferredWidth: statusLabel.implicitWidth + 20
                    Layout.preferredHeight: 28
                    radius: 14
                    color: card.statusColor()

                    Label {
                        id: statusLabel
                        anchors.centerIn: parent
                        text: card.status
                        color: "white"
                        font.pixelSize: 11
                        font.bold: true
                    }
                }
            }

            Label {
                text: card.category + " | " + card.inventoryNumber
                color: "#52635a"
                font.pixelSize: 13
            }

            Label {
                text: "Год: " + card.year
                      + "    Моточасы: " + card.currentHours
                      + "    Интервал ТО: " + card.serviceInterval
                color: "#66756c"
                font.pixelSize: 12
            }

            Label {
                text: "Место: " + (card.location || "не указано")
                      + "    Ответственный: "
                      + (card.responsible || "не указан")
                color: "#66756c"
                font.pixelSize: 12
                elide: Text.ElideRight
                Layout.fillWidth: true
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: 10

                Label {
                    text: "Состояние"
                    color: "#52635a"
                    font.pixelSize: 12
                }

                ProgressBar {
                    from: 0
                    to: 100
                    value: card.condition
                    Layout.fillWidth: true
                }

                Label {
                    text: card.condition + " %"
                    color: "#17211b"
                    font.bold: true
                    Layout.preferredWidth: 45
                }
            }
        }

        Rectangle {
            Layout.preferredWidth: 1
            Layout.fillHeight: true
            color: "#e2e8e4"
        }

        ColumnLayout {
            Layout.preferredWidth: 130
            spacing: 7

            Button {
                text: "Подробнее"
                Layout.fillWidth: true
                onClicked: card.detailsRequested()
            }

            Button {
                text: "Изменить"
                Layout.fillWidth: true
                onClicked: card.editRequested()
            }

            Button {
                text: "Удалить"
                Layout.fillWidth: true
                palette.buttonText: "#b91c1c"
                onClicked: card.deleteRequested()
            }
        }
    }
}
