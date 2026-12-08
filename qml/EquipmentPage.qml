import QtQuick
import QtQuick.Controls
import QtQuick.Layouts


Item {
    id: page

    property var controller
    property var model
    property var categories: []
    property var statuses: []
    property var categoryFilterValues: []
    property var statusFilterValues: []
    property int minimumYear: 1950
    property int maximumYear: 2100
    property int pendingDeleteId: 0

    function applyFilters() {
    if (!controller)
        return

    controller.loadEquipment(
        searchField.text,
        categoryFilter.currentText,
        statusFilter.currentText,
        activeFilter.currentText
        )
    }

    onVisibleChanged: {
        if (visible)
            Qt.callLater(applyFilters)
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 24
        spacing: 16

        RowLayout {
            Layout.fillWidth: true
            spacing: 12

            TextField {
                id: searchField
                placeholderText: "Поиск по названию или инвентарному номеру"
                Layout.fillWidth: true
                Layout.minimumWidth: 260
                onTextChanged: page.applyFilters()
            }

            ComboBox {
                id: categoryFilter
                model: page.categoryFilterValues
                Layout.preferredWidth: 190
                onActivated: page.applyFilters()
            }

            ComboBox {
                id: statusFilter
                model: page.statusFilterValues
                Layout.preferredWidth: 205
                onActivated: page.applyFilters()
            }

            Button {
                text: "Добавить технику"
                highlighted: true
                onClicked: equipmentForm.openForCreate()
            }
        }

        RowLayout {
            Layout.fillWidth: true
            spacing: 10

            Label {
                text: "Активность:"
                color: "#66756c"
            }

            ComboBox {
                id: activeFilter
                model: ["Все", "Активные", "Неактивные"]
                Layout.preferredWidth: 180
                onActivated: page.applyFilters()
            }

            Item {
                Layout.fillWidth: true
            }
        }

        Label {
            text: "Найдено записей: " + equipmentList.count
            color: "#66756c"
            font.pixelSize: 12
        }

        ListView {
            id: equipmentList

            Layout.fillWidth: true
            Layout.fillHeight: true
            model: page.model
            spacing: 12
            clip: true
            boundsBehavior: Flickable.StopAtBounds

            ScrollBar.vertical: ScrollBar {}

            delegate: EquipmentCard {
                required property int index

                width: equipmentList.width

                onDetailsRequested: {
                    equipmentDetails.openFor(page.model.get(index))
                }

                onEditRequested: {
                    equipmentForm.openForEdit(page.model.get(index))
                }

                onDeleteRequested: {
                    page.pendingDeleteId = equipmentId
                    deleteDialog.open()
                }
            }

            Label {
                anchors.centerIn: parent
                visible: equipmentList.count === 0
                text: "По заданным условиям техника не найдена."
                color: "#66756c"
                font.pixelSize: 15
            }
        }
    }

    EquipmentForm {
        id: equipmentForm
        controller: page.controller
        categories: page.categories
        statuses: page.statuses
        minimumYear: page.minimumYear
        maximumYear: page.maximumYear
    }

    EquipmentDetails {
        id: equipmentDetails
    }

    Dialog {
        id: deleteDialog

        parent: Overlay.overlay
        width: 430
        x: Math.round((parent.width - width) / 2)
        y: Math.round((parent.height - height) / 2)
        title: "Удаление техники"
        modal: true
        standardButtons: Dialog.Yes | Dialog.No

        contentItem: Label {
            text: "Удалить выбранную технику? История её обслуживания также будет удалена."
            color: "#17211b"
            padding: 16
            wrapMode: Text.WordWrap
        }

        onAccepted: {
            page.controller.deleteEquipment(page.pendingDeleteId)
            page.pendingDeleteId = 0
        }

        onRejected: page.pendingDeleteId = 0
    }
}
