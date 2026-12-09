import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: page

    property var controller
    property var serviceTypes: []
    property var equipmentOptions: []
    property var reportData: ({})

    ListModel { id: formEquipmentModel }

    function selectedEquipmentId() {
        var index = equipmentBox.currentIndex
        if (index < 0 || index >= equipmentOptions.length)
            return 0
        return Number(equipmentOptions[index].id)
    }

    function refresh() {
        if (!controller)
            return

        var previousId = selectedEquipmentId()
        equipmentOptions = controller.reportEquipmentList()
        formEquipmentModel.clear()

        for (var i = 0; i < equipmentOptions.length; i++) {
            formEquipmentModel.append({
                "id": Number(equipmentOptions[i].id),
                "name": String(equipmentOptions[i].label)
            })
        }

        if (equipmentOptions.length === 0) {
            equipmentBox.currentIndex = -1
            reportData = ({})
            return
        }

        var nextIndex = 0
        for (var j = 0; j < equipmentOptions.length; j++) {
            if (Number(equipmentOptions[j].id) === previousId) {
                nextIndex = j
                break
            }
        }
        equipmentBox.currentIndex = nextIndex
        loadReport()
    }

    function loadReport() {
        var equipmentId = selectedEquipmentId()
        reportData = equipmentId > 0
                     ? controller.equipmentReport(equipmentId) : ({})
    }

    onVisibleChanged: {
        if (visible)
            Qt.callLater(refresh)
    }

    MaintenanceForm {
        id: maintenanceForm
        controller: page.controller
        equipmentListModel: formEquipmentModel
        serviceTypes: page.serviceTypes
    }

    ScrollView {
        id: view
        anchors.fill: parent
        anchors.margins: 24
        contentWidth: availableWidth
        clip: true

        ColumnLayout {
            width: view.availableWidth
            spacing: 16

            Label {
                text: "Проведение ТО по машине"
                font.pixelSize: 20
                font.bold: true
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: 12

                ComboBox {
                    id: equipmentBox
                    Layout.fillWidth: true
                    model: page.equipmentOptions
                    textRole: "label"
                    onActivated: page.loadReport()
                }

                Button {
                    text: "Провести ТО"
                    enabled: page.selectedEquipmentId() > 0
                    onClicked: maintenanceForm.openForCreate(
                                   page.selectedEquipmentId())
                }
            }

            Label {
                visible: page.equipmentOptions.length === 0
                text: "Техника пока не добавлена."
            }

            Label {
                visible: page.equipmentOptions.length > 0
                text: "Записей ТО: "
                      + String(page.reportData.maintenanceCount || 0)
                      + "    Последнее ТО: "
                      + (page.reportData.lastMaintenanceDate || "нет")
                font.bold: true
            }

            Label {
                visible: page.equipmentOptions.length > 0
                text: "История обслуживания"
                font.pixelSize: 17
                font.bold: true
            }

            Label {
                visible: page.equipmentOptions.length > 0
                         && (!page.reportData.history
                             || page.reportData.history.length === 0)
                text: "Записей ТО пока нет."
            }

            Repeater {
                model: page.reportData.history ? page.reportData.history : []

                delegate: Rectangle {
                    required property var modelData

                    Layout.fillWidth: true
                    Layout.preferredHeight: recordText.implicitHeight + 24
                    color: "#ffffff"
                    radius: 8
                    border.color: "#d8e1dc"

                    Label {
                        id: recordText
                        anchors.left: parent.left
                        anchors.right: parent.right
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.margins: 12
                        text: modelData.serviceDate + " — "
                              + modelData.serviceType
                              + " · " + modelData.hoursAtService + " м/ч"
                              + " · " + modelData.cost + " руб."
                        wrapMode: Text.WordWrap
                    }
                }
            }
        }
    }
}
