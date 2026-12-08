import QtQuick
import QtQuick.Controls
import QtQuick.Layouts


Dialog {
    id: form

    property var controller
    property var categories: []
    property var statuses: []
    property int minimumYear: 1950
    property int maximumYear: 2100
    property int equipmentId: 0

    parent: Overlay.overlay
    width: Math.min(650, parent ? parent.width - 40 : 650)
    height: Math.min(680, parent ? parent.height - 40 : 680)
    x: Math.round((parent.width - width) / 2)
    y: Math.round((parent.height - height) / 2)
    modal: true
    padding: 20
    closePolicy: Popup.CloseOnEscape

    function findValueIndex(values, value) {
        for (var index = 0; index < values.length; index++) {
            if (values[index] === value)
                return index
        }
        return 0
    }

    function integerText(value) {
        return String(value)
    }

    function integerValue(text, fallback) {
        var cleaned = String(text).replace(/\s/g, "")
        var result = parseInt(cleaned)
        return isNaN(result) ? fallback : result
    }

    function openForCreate() {
        equipmentId = 0
        title = "Добавление техники"
        nameField.clear()
        categoryBox.currentIndex = 0
        inventoryField.clear()
        yearSpin.value = maximumYear
        statusBox.currentIndex = 0
        locationField.clear()
        responsibleField.clear()
        hoursSpin.value = 0
        conditionSlider.value = 100
        intervalSpin.value = 250
        activeCheck.checked = true
        open()
        nameField.forceActiveFocus()
    }

    function openForEdit(data) {
        equipmentId = data.id || 0
        title = "Редактирование техники"
        nameField.text = data.name || ""
        categoryBox.currentIndex = findValueIndex(categories, data.category)
        inventoryField.text = data.inventoryNumber || ""
        yearSpin.value = data.year || maximumYear
        statusBox.currentIndex = findValueIndex(statuses, data.status)
        locationField.text = data.location || ""
        responsibleField.text = data.responsible || ""
        hoursSpin.value = data.currentHours || 0
        conditionSlider.value = data.condition === undefined ? 100 : data.condition
        intervalSpin.value = data.serviceInterval || 250
        activeCheck.checked = data.active === undefined ? true : data.active
        open()
        nameField.forceActiveFocus()
    }

    function save() {
        var success = controller.saveEquipment({
            "id": equipmentId,
            "name": nameField.text,
            "category": categoryBox.currentText,
            "inventoryNumber": inventoryField.text,
            "year": yearSpin.value,
            "status": statusBox.currentText,
            "location": locationField.text,
            "responsible": responsibleField.text,
            "currentHours": hoursSpin.value,
            "condition": Math.round(conditionSlider.value),
            "serviceInterval": intervalSpin.value,
            "active": activeCheck.checked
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
                text: "Основные сведения"
                color: "#17211b"
                font.pixelSize: 17
                font.bold: true
                Layout.bottomMargin: 4
            }

            GridLayout {
                Layout.fillWidth: true
                columns: 2
                columnSpacing: 16
                rowSpacing: 12

                Label { text: "Название:"; color: "#33443a" }
                TextField {
                    id: nameField
                    placeholderText: "Например, МТЗ-82"
                    Layout.fillWidth: true
                }

                Label { text: "Категория:"; color: "#33443a" }
                ComboBox {
                    id: categoryBox
                    model: form.categories
                    Layout.fillWidth: true
                }

                Label { text: "Инвентарный номер:"; color: "#33443a" }
                TextField {
                    id: inventoryField
                    placeholderText: "Например, TR-001"
                    Layout.fillWidth: true
                }

                Label { text: "Год выпуска:"; color: "#33443a" }
                SpinBox {
                    id: yearSpin
                    from: form.minimumYear
                    to: form.maximumYear
                    value: form.maximumYear
                    editable: true
                    Layout.fillWidth: true
                    textFromValue: function(value, locale) {
                        return form.integerText(value)
                    }
                    valueFromText: function(text, locale) {
                        return form.integerValue(text, form.minimumYear)
                    }
                }

                Label { text: "Статус:"; color: "#33443a" }
                ComboBox {
                    id: statusBox
                    model: form.statuses
                    Layout.fillWidth: true
                }

                Label { text: "Местоположение:"; color: "#33443a" }
                TextField {
                    id: locationField
                    placeholderText: "Бригада, гараж или площадка"
                    Layout.fillWidth: true
                }

                Label { text: "Ответственный:"; color: "#33443a" }
                TextField {
                    id: responsibleField
                    placeholderText: "Фамилия и инициалы"
                    Layout.fillWidth: true
                }

                Label { text: "Текущие моточасы:"; color: "#33443a" }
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
                        return form.integerValue(text, 0)
                    }
                }

                Label { text: "Интервал ТО:"; color: "#33443a" }
                SpinBox {
                    id: intervalSpin
                    from: 1
                    to: 100000
                    value: 250
                    editable: true
                    Layout.fillWidth: true
                    textFromValue: function(value, locale) {
                        return form.integerText(value)
                    }
                    valueFromText: function(text, locale) {
                        return form.integerValue(text, 250)
                    }
                }

                Label { text: "Состояние:"; color: "#33443a" }
                RowLayout {
                    Layout.fillWidth: true

                    Slider {
                        id: conditionSlider
                        from: 0
                        to: 100
                        stepSize: 1
                        value: 100
                        Layout.fillWidth: true
                    }

                    Label {
                        text: Math.round(conditionSlider.value) + " %"
                        color: "#17211b"
                        font.bold: true
                        Layout.preferredWidth: 48
                    }
                }

                Label { text: "Используется:"; color: "#33443a" }
                CheckBox {
                    id: activeCheck
                    text: "Активная техника"
                    checked: true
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
                Layout.topMargin: 4

                Item { Layout.fillWidth: true }

                Button {
                    text: "Отмена"
                    onClicked: form.close()
                }

                Button {
                    text: "Сохранить"
                    highlighted: true
                    onClicked: form.save()
                }
            }
        }
    }
}
