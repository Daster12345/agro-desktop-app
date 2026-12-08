import QtQuick
import QtQuick.Controls
import QtQuick.Layouts


Dialog {
    id: form

    property var controller
    property var equipmentListModel
    property var serviceTypes: []
    property int recordId: 0

    parent: Overlay.overlay
    width: Math.min(620, parent ? parent.width - 40 : 620)
    height: Math.min(590, parent ? parent.height - 40 : 590)
    x: Math.round((parent.width - width) / 2)
    y: Math.round((parent.height - height) / 2)
    modal: true
    padding: 20
    closePolicy: Popup.CloseOnEscape

    function findTypeIndex(value) {
        for (var index = 0; index < serviceTypes.length; index++) {
            if (serviceTypes[index] === value)
                return index
        }
        return 0
    }

    function selectEquipment(equipmentId) {
        for (var index = 0; index < equipmentBox.count; index++) {
            var data = equipmentListModel.get(index)
            if (data.id === equipmentId) {
                equipmentBox.currentIndex = index
                return
            }
        }

        equipmentBox.currentIndex = equipmentBox.count > 0 ? 0 : -1
    }

    function integerText(value) {
        return String(value)
    }

    function integerValue(text) {
        var cleaned = String(text).replace(/\s/g, "")
        var result = parseInt(cleaned)
        return isNaN(result) ? 0 : result
    }

    function openForCreate(equipmentId) {
        recordId = 0
        title = "Добавление обслуживания"
        selectEquipment(equipmentId)
        dateField.text = Qt.formatDate(new Date(), "yyyy-MM-dd")
        typeBox.currentIndex = 0
        hoursSpin.value = 0
        costField.text = "0"
        descriptionField.clear()
        open()
    }

    function openForEdit(data) {
        recordId = data.id || 0
        title = "Редактирование обслуживания"
        selectEquipment(data.equipmentId)
        dateField.text = data.serviceDate || ""
        typeBox.currentIndex = findTypeIndex(data.serviceType)
        hoursSpin.value = data.hoursAtService || 0
        costField.text = String(data.cost === undefined ? 0 : data.cost)
        descriptionField.text = data.description || ""
        open()
    }

    function save() {
        var selectedEquipment = equipmentListModel.get(
            equipmentBox.currentIndex
        )

        var success = controller.saveMaintenance({
            "id": recordId,
            "equipmentId": selectedEquipment.id || 0,
            "serviceDate": dateField.text,
            "serviceType": typeBox.currentText,
            "hoursAtService": hoursSpin.value,
            "cost": costField.text,
            "description": descriptionField.text
        })

        if (success)
            close()
    }

    contentItem: ScrollView {
        id: formScroll
        clip: true
        contentWidth: availableWidth

        ColumnLayout {
            width: formScroll.availableWidth
            spacing: 14

            Label {
                text: "Сведения о выполненных работах"
                color: "#17211b"
                font.pixelSize: 17
                font.bold: true
            }

            GridLayout {
                Layout.fillWidth: true
                columns: 2
                columnSpacing: 16
                rowSpacing: 13

                Label { text: "Техника:"; color: "#33443a" }
                ComboBox {
                    id: equipmentBox
                    model: form.equipmentListModel
                    textRole: "name"
                    Layout.fillWidth: true
                }

                Label { text: "Дата:"; color: "#33443a" }
                TextField {
                    id: dateField
                    placeholderText: "ГГГГ-ММ-ДД"
                    Layout.fillWidth: true
                }

                Label { text: "Вид обслуживания:"; color: "#33443a" }
                ComboBox {
                    id: typeBox
                    model: form.serviceTypes
                    Layout.fillWidth: true
                }

                Label { text: "Моточасы:"; color: "#33443a" }
                SpinBox {
                    id: hoursSpin
                    from: 0
                    to: 10000000
                    editable: true
                    Layout.fillWidth: true
                    textFromValue: function(value, locale) {
                        return form.integerText(value)
                    }
                    valueFromText: function(text, locale) {
                        return form.integerValue(text)
                    }
                }

                Label { text: "Стоимость:"; color: "#33443a" }
                TextField {
                    id: costField
                    placeholderText: "0,00"
                    inputMethodHints: Qt.ImhFormattedNumbersOnly
                    Layout.fillWidth: true
                }

                Label {
                    text: "Описание:"
                    color: "#33443a"
                    Layout.alignment: Qt.AlignTop
                    Layout.topMargin: 8
                }

                ScrollView {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 125

                    TextArea {
                        id: descriptionField
                        placeholderText: "Какие работы были выполнены"
                        wrapMode: TextEdit.WordWrap
                    }
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 1
                color: "#dfe7e2"
                Layout.topMargin: 6
            }

            RowLayout {
                Layout.fillWidth: true

                Item { Layout.fillWidth: true }

                Button {
                    text: "Отмена"
                    onClicked: form.close()
                }

                Button {
                    text: "Сохранить"
                    highlighted: true
                    enabled: equipmentBox.count > 0
                    onClicked: form.save()
                }
            }
        }
    }
}
