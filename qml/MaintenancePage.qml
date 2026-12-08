import QtQuick
import QtQuick.Controls
import QtQuick.Layouts


Item {
    id: page

    property var controller
    property var model
    property var equipmentListModel
    property var serviceTypes: []
    property int pendingDeleteId: 0

    function selectedEquipmentId() {
        if (equipmentFilter.currentIndex < 0)
            return 0

        var data = equipmentListModel.get(equipmentFilter.currentIndex)
        return data.id || 0
    }

    function reloadPage() {
        if (!controller)
            return

        // Для списков обслуживания нужна вся активная техника без фильтров.
        controller.loadEquipment("", "Все", "Все", "Активные")
        controller.loadMaintenance(0)
        equipmentFilter.currentIndex = equipmentFilter.count > 0 ? 0 : -1
    }

    onVisibleChanged: {
        if (visible)
            Qt.callLater(reloadPage)
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 24
        spacing: 16

        RowLayout {
            Layout.fillWidth: true
            spacing: 12

            ComboBox {
                id: equipmentFilter
                model: page.equipmentListModel
                textRole: "name"
                Layout.fillWidth: true
                Layout.minimumWidth: 260
            }

            Button {
                text: "Показать выбранную"
                enabled: equipmentFilter.count > 0
                onClicked: page.controller.loadMaintenance(
                    page.selectedEquipmentId()
                )
            }

            Button {
                text: "Все записи"
                onClicked: page.controller.loadMaintenance(0)
            }

            Button {
                text: "Добавить ТО"
                highlighted: true
                enabled: equipmentFilter.count > 0
                onClicked: maintenanceForm.openForCreate(
                    page.selectedEquipmentId()
                )
            }
        }

        Label {
            text: "Записей обслуживания: " + maintenanceList.count
            color: "#66756c"
            font.pixelSize: 12
        }

        ListView {
            id: maintenanceList

            Layout.fillWidth: true
            Layout.fillHeight: true
            model: page.model
            spacing: 11
            clip: true
            boundsBehavior: Flickable.StopAtBounds

            ScrollBar.vertical: ScrollBar {}

            delegate: Rectangle {
                required property int index
                required property int recordId
                required property string equipmentName
                required property string inventoryNumber
                required property string serviceDate
                required property string serviceType
                required property int hoursAtService
                required property real cost
                required property string description

                width: maintenanceList.width
                height: 136
                color: "#ffffff"
                radius: 10
                border.color: "#dfe7e2"

                RowLayout {
                    anchors.fill: parent
                    anchors.margins: 17
                    spacing: 18

                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 6

                        RowLayout {
                            Layout.fillWidth: true

                            Label {
                                text: equipmentName
                                color: "#17211b"
                                font.pixelSize: 17
                                font.bold: true
                                Layout.fillWidth: true
                                elide: Text.ElideRight
                            }

                            Rectangle {
                                Layout.preferredWidth: typeLabel.implicitWidth + 20
                                Layout.preferredHeight: 27
                                radius: 14
                                color: "#2f855a"

                                Label {
                                    id: typeLabel
                                    anchors.centerIn: parent
                                    text: serviceType
                                    color: "white"
                                    font.pixelSize: 11
                                    font.bold: true
                                }
                            }
                        }

                        Label {
                            text: inventoryNumber
                                  + " | дата: " + serviceDate
                                  + " | " + hoursAtService + " м/ч"
                            color: "#52635a"
                            font.pixelSize: 12
                        }

                        Label {
                            text: description || "Описание не указано"
                            color: "#66756c"
                            font.pixelSize: 12
                            elide: Text.ElideRight
                            Layout.fillWidth: true
                        }

                        Label {
                            text: "Стоимость: "
                                  + Number(cost).toLocaleString(
                                      Qt.locale("ru_RU"), "f", 2
                                  )
                                  + " руб."
                            color: "#17211b"
                            font.bold: true
                        }
                    }

                    Rectangle {
                        Layout.preferredWidth: 1
                        Layout.fillHeight: true
                        color: "#e2e8e4"
                    }

                    ColumnLayout {
                        Layout.preferredWidth: 125

                        Button {
                            text: "Изменить"
                            Layout.fillWidth: true
                            onClicked: maintenanceForm.openForEdit(
                                page.model.get(index)
                            )
                        }

                        Button {
                            text: "Удалить"
                            Layout.fillWidth: true
                            palette.buttonText: "#b91c1c"
                            onClicked: {
                                page.pendingDeleteId = recordId
                                deleteDialog.open()
                            }
                        }
                    }
                }
            }

            Label {
                anchors.centerIn: parent
                visible: maintenanceList.count === 0
                text: "Записи технического обслуживания не найдены."
                color: "#66756c"
                font.pixelSize: 15
            }
        }
    }

    MaintenanceForm {
        id: maintenanceForm
        controller: page.controller
        equipmentListModel: page.equipmentListModel
        serviceTypes: page.serviceTypes
    }

    Dialog {
        id: deleteDialog

        parent: Overlay.overlay
        width: 420
        x: Math.round((parent.width - width) / 2)
        y: Math.round((parent.height - height) / 2)
        title: "Удаление обслуживания"
        modal: true
        standardButtons: Dialog.Yes | Dialog.No

        contentItem: Label {
            text: "Удалить выбранную запись технического обслуживания?"
            color: "#17211b"
            padding: 16
            wrapMode: Text.WordWrap
        }

        onAccepted: {
            page.controller.deleteMaintenance(page.pendingDeleteId)
            page.pendingDeleteId = 0
        }

        onRejected: page.pendingDeleteId = 0
    }
}
