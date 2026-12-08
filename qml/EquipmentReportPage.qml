import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: page

    property var controller
    property var equipmentOptions: []
    property var reportData: ({})

    function refresh() {
        if (!controller)
            return

        var selectedId = 0
        if (equipmentSelector.currentIndex >= 0
                && equipmentSelector.currentIndex < equipmentOptions.length) {
            selectedId = Number(
                equipmentOptions[equipmentSelector.currentIndex].id
            )
        }

        equipmentOptions = controller.reportEquipmentList()

        if (equipmentOptions.length === 0) {
            equipmentSelector.currentIndex = -1
            reportData = ({})
            return
        }

        var index = 0
        for (var i = 0; i < equipmentOptions.length; i++) {
            if (Number(equipmentOptions[i].id) === selectedId) {
                index = i
                break
            }
        }

        equipmentSelector.currentIndex = index
        loadReport()
    }

    function loadReport() {
        if (!controller || equipmentSelector.currentIndex < 0
                || equipmentSelector.currentIndex >= equipmentOptions.length) {
            reportData = ({})
            return
        }

        var equipmentId = Number(
            equipmentOptions[equipmentSelector.currentIndex].id
        )
        reportData = controller.equipmentReport(equipmentId)
    }

    onVisibleChanged: {
        if (visible)
            Qt.callLater(refresh)
    }

    component MetricCard: Rectangle {
        property string caption: ""
        property string cardValue: ""

        Layout.fillWidth: true
        Layout.preferredHeight: 105
        color: "#ffffff"
        radius: 8
        border.color: "#d8e1dc"

        Column {
            anchors.left: parent.left
            anchors.leftMargin: 18
            anchors.verticalCenter: parent.verticalCenter
            spacing: 8

            Label {
                text: parent.parent.caption
                color: "#66756c"
                font.pixelSize: 13
            }

            Label {
                text: parent.parent.cardValue
                color: "#245f43"
                font.pixelSize: 21
                font.bold: true
            }
        }
    }

    ScrollView {
        id: reportScroll

        anchors.fill: parent
        anchors.margins: 24
        contentWidth: availableWidth
        clip: true

        ColumnLayout {
            width: reportScroll.availableWidth
            spacing: 18

            Label {
                text: "Отчёт по машине"
                color: "#17211b"
                font.pixelSize: 20
                font.bold: true
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: 12

                Label {
                    text: "Техника:"
                    color: "#52635a"
                }

                ComboBox {
                    id: equipmentSelector
                    Layout.preferredWidth: 420
                    model: page.equipmentOptions
                    textRole: "label"
                    onActivated: page.loadReport()
                }

                Button {
                    text: "Обновить"
                    onClicked: page.refresh()
                }

                Item {
                    Layout.fillWidth: true
                }
            }

            Label {
                visible: page.equipmentOptions.length === 0
                text: "Техника пока не добавлена."
                color: "#66756c"
                font.pixelSize: 15
            }

            Label {
                visible: page.equipmentOptions.length > 0
                text: page.reportData.name
                      ? page.reportData.name + " — "
                        + page.reportData.inventoryNumber
                      : ""
                color: "#17211b"
                font.pixelSize: 18
                font.bold: true
            }

            RowLayout {
                Layout.fillWidth: true
                visible: page.equipmentOptions.length > 0
                spacing: 12

                MetricCard {
                    caption: "Записей ТО"
                    cardValue: String(page.reportData.maintenanceCount || 0)
                }

                MetricCard {
                    caption: "Общие расходы"
                    cardValue: Number(page.reportData.totalCost || 0)
                               .toLocaleString(Qt.locale("ru_RU"), "f", 2)
                               + " руб."
                }

                MetricCard {
                    caption: "Последнее ТО"
                    cardValue: page.reportData.lastMaintenanceDate
                               ? page.reportData.lastMaintenanceDate
                               : "Нет записей"
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: historyColumn.implicitHeight + 36
                visible: page.equipmentOptions.length > 0
                color: "#ffffff"
                radius: 8
                border.color: "#d8e1dc"

                ColumnLayout {
                    id: historyColumn

                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.top: parent.top
                    anchors.margins: 18
                    spacing: 12

                    Label {
                        text: "История обслуживания"
                        color: "#17211b"
                        font.pixelSize: 17
                        font.bold: true
                    }

                    Label {
                        visible: !page.reportData.history
                                 || page.reportData.history.length === 0
                        text: "Записей ТО пока нет."
                        color: "#66756c"
                    }

                    Repeater {
                        model: page.reportData.history
                               ? page.reportData.history : []

                        delegate: Rectangle {
                            required property var modelData

                            Layout.fillWidth: true
                            Layout.preferredHeight: recordColumn.implicitHeight + 24
                            color: "#f7faf8"
                            radius: 6
                            border.color: "#e1e9e4"

                            ColumnLayout {
                                id: recordColumn

                                anchors.left: parent.left
                                anchors.right: parent.right
                                anchors.top: parent.top
                                anchors.margins: 12
                                spacing: 5

                                Label {
                                    text: modelData.serviceDate
                                          + " — " + modelData.serviceType
                                    color: "#17211b"
                                    font.bold: true
                                }

                                Label {
                                    text: "Моточасы: "
                                          + modelData.hoursAtService
                                          + " м/ч · Расходы: "
                                          + Number(modelData.cost)
                                            .toLocaleString(
                                                Qt.locale("ru_RU"), "f", 2
                                            )
                                          + " руб."
                                    color: "#52635a"
                                }

                                Label {
                                    visible: modelData.description !== ""
                                    text: modelData.description
                                    color: "#66756c"
                                    wrapMode: Text.WordWrap
                                    Layout.fillWidth: true
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}