import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Layouts

Item {
    id: page
    property var controller
    property var statistics: ({})
    property var categoryData: []
    property var monthlyData: []
    property var serviceData: []
    property var statusData: []

    function value(name) {
        return statistics && statistics[name] !== undefined
               ? Number(statistics[name]) : 0
    }

    function maximumCategoryCount() {
        var maximum = 1
        for (var i = 0; i < categoryData.length; i++)
            maximum = Math.max(maximum, Number(categoryData[i].count))
        return maximum
    }

    function maximumMonthlyCost() {
        var maximum = 1
        for (var i = 0; i < monthlyData.length; i++)
            maximum = Math.max(maximum, Number(monthlyData[i].cost))
        return maximum
    }

    function statusColor(status) {
        if (status === "Просрочено") return "#b91c1c"
        if (status === "Скоро") return "#a16207"
        return "#2f855a"
    }

    function refresh() {
        if (!controller) return
        statistics = controller.dashboard()
        categoryData = controller.categoryStatistics()
        monthlyData = controller.monthlyCosts()
        serviceData = controller.serviceStatuses()
        statusData = [
            {"name": "Исправна", "count": value("working")},
            {"name": "Требует обслуживания", "count": value("needs_service")},
            {"name": "В ремонте", "count": value("in_repair")},
            {"name": "Списана", "count": value("written_off")}
        ]
    }

    onVisibleChanged: if (visible) Qt.callLater(refresh)

    component MetricCard: Rectangle {
        property string caption: ""
        property string cardValue: "0"
        property bool warning: false
        Layout.fillWidth: true
        Layout.preferredHeight: 94
        color: "#ffffff"
        radius: 8
        border.color: "#d8e1dc"

        Column {
            anchors.left: parent.left
            anchors.leftMargin: 18
            anchors.verticalCenter: parent.verticalCenter
            spacing: 7
            Label { text: parent.parent.caption; color: "#66756c"; font.pixelSize: 12 }
            Label {
                text: parent.parent.cardValue
                color: parent.parent.warning ? "#b91c1c" : "#245f43"
                font.pixelSize: 23
                font.bold: true
            }
        }
    }

    ScrollView {
        id: analyticsScroll
        anchors.fill: parent
        anchors.margins: 24
        contentWidth: availableWidth
        clip: true

        ColumnLayout {
            width: analyticsScroll.availableWidth
            spacing: 16

            RowLayout {
                Layout.fillWidth: true
                ColumnLayout {
                    spacing: 2
                    Label { text: "Аналитика парка"; color: "#17211b"; font.pixelSize: 20; font.bold: true }
                    Label {
                        text: "Диаграммы автоматически обновляются после изменения данных"
                        color: "#66756c"
                        font.pixelSize: 13
                    }
                }
                Item { Layout.fillWidth: true }
                Button { text: "Обновить"; onClicked: page.refresh() }
                Button { text: "Экспорт CSV"; highlighted: true; onClicked: folderDialog.open() }
            }

            GridLayout {
                Layout.fillWidth: true
                columns: 4
                columnSpacing: 12
                MetricCard { caption: "Всего техники"; cardValue: String(page.value("total_equipment")) }
                MetricCard { caption: "Операций ТО"; cardValue: String(page.value("maintenance_operations")) }
                MetricCard {
                    caption: "Просрочено ТО"
                    cardValue: String(page.value("overdue_service"))
                    warning: page.value("overdue_service") > 0
                }
                MetricCard {
                    caption: "Расходы на обслуживание"
                    cardValue: page.value("total_maintenance_cost")
                               .toLocaleString(Qt.locale("ru_RU"), "f", 2) + " руб."
                }
            }

            RowLayout {
                Layout.fillWidth: true
                Layout.alignment: Qt.AlignTop
                spacing: 14

                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: statusColumn.implicitHeight + 34
                    color: "#ffffff"
                    radius: 8
                    border.color: "#d8e1dc"
                    ColumnLayout {
                        id: statusColumn
                        anchors.left: parent.left
                        anchors.right: parent.right
                        anchors.top: parent.top
                        anchors.margins: 17
                        spacing: 10
                        Label { text: "Техника по состоянию"; color: "#17211b"; font.pixelSize: 16; font.bold: true }
                        Repeater {
                            model: page.statusData
                            delegate: ColumnLayout {
                                required property var modelData
                                Layout.fillWidth: true
                                spacing: 4
                                RowLayout {
                                    Layout.fillWidth: true
                                    Label { text: modelData.name; color: "#52635a"; Layout.fillWidth: true }
                                    Label { text: modelData.count; color: "#17211b"; font.bold: true }
                                }
                                Rectangle {
                                    Layout.fillWidth: true
                                    Layout.preferredHeight: 12
                                    color: "#e7eeea"
                                    radius: 4
                                    Rectangle {
                                        width: parent.width * (page.value("total_equipment") > 0
                                               ? Number(modelData.count) / page.value("total_equipment") : 0)
                                        height: parent.height
                                        radius: 4
                                        color: modelData.name === "В ремонте" || modelData.name === "Списана"
                                               ? "#75827b" : "#2f855a"
                                    }
                                }
                            }
                        }
                    }
                }

                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: categoryColumn.implicitHeight + 34
                    color: "#ffffff"
                    radius: 8
                    border.color: "#d8e1dc"
                    ColumnLayout {
                        id: categoryColumn
                        anchors.left: parent.left
                        anchors.right: parent.right
                        anchors.top: parent.top
                        anchors.margins: 17
                        spacing: 10
                        Label { text: "Техника по категориям"; color: "#17211b"; font.pixelSize: 16; font.bold: true }
                        Label {
                            visible: page.categoryData.length === 0
                            text: "Техника пока не добавлена"
                            color: "#66756c"
                        }
                        Repeater {
                            model: page.categoryData
                            delegate: ColumnLayout {
                                required property var modelData
                                Layout.fillWidth: true
                                spacing: 4
                                RowLayout {
                                    Layout.fillWidth: true
                                    Label { text: modelData.category; color: "#52635a"; Layout.fillWidth: true }
                                    Label { text: modelData.count; color: "#17211b"; font.bold: true }
                                }
                                Rectangle {
                                    Layout.fillWidth: true
                                    Layout.preferredHeight: 12
                                    color: "#e7eeea"
                                    radius: 4
                                    Rectangle {
                                        width: parent.width * Number(modelData.count) / page.maximumCategoryCount()
                                        height: parent.height
                                        radius: 4
                                        color: "#2f855a"
                                    }
                                }
                            }
                        }
                    }
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 270
                color: "#ffffff"
                radius: 8
                border.color: "#d8e1dc"
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 18
                    spacing: 10
                    Label { text: "Расходы на обслуживание по месяцам"; color: "#17211b"; font.pixelSize: 16; font.bold: true }
                    Label {
                        visible: page.monthlyData.length === 0
                        text: "Расходы пока не зарегистрированы"
                        color: "#66756c"
                    }
                    RowLayout {
                        visible: page.monthlyData.length > 0
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        Layout.alignment: Qt.AlignBottom
                        spacing: 12
                        Repeater {
                            model: page.monthlyData
                            delegate: ColumnLayout {
                                required property var modelData
                                Layout.fillWidth: true
                                Layout.fillHeight: true
                                spacing: 5
                                Item { Layout.fillHeight: true }
                                Label {
                                    Layout.alignment: Qt.AlignHCenter
                                    text: Number(modelData.cost).toLocaleString(Qt.locale("ru_RU"), "f", 0)
                                    color: "#52635a"
                                    font.pixelSize: 11
                                }
                                Rectangle {
                                    Layout.alignment: Qt.AlignHCenter
                                    Layout.preferredWidth: Math.min(70, Math.max(28, parent.width - 10))
                                    Layout.preferredHeight: Math.max(8, 125 * Number(modelData.cost) / page.maximumMonthlyCost())
                                    color: "#2f855a"
                                    radius: 4
                                }
                                Label {
                                    Layout.alignment: Qt.AlignHCenter
                                    text: modelData.month
                                    color: "#17211b"
                                    font.pixelSize: 11
                                }
                            }
                        }
                    }
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: serviceColumn.implicitHeight + 36
                color: "#ffffff"
                radius: 8
                border.color: "#d8e1dc"
                ColumnLayout {
                    id: serviceColumn
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.top: parent.top
                    anchors.margins: 17
                    spacing: 9
                    Label { text: "Контроль сроков обслуживания"; color: "#17211b"; font.pixelSize: 16; font.bold: true }
                    Label { visible: page.serviceData.length === 0; text: "Нет данных для расчёта"; color: "#66756c" }
                    Repeater {
                        model: page.serviceData
                        delegate: Rectangle {
                            required property var modelData
                            Layout.fillWidth: true
                            Layout.preferredHeight: 58
                            color: "#f7faf8"
                            radius: 6
                            border.color: "#e2e8e4"
                            RowLayout {
                                anchors.fill: parent
                                anchors.leftMargin: 13
                                anchors.rightMargin: 13
                                ColumnLayout {
                                    spacing: 2
                                    Label { text: modelData.name; color: "#17211b"; font.bold: true }
                                    Label {
                                        text: modelData.inventory_number + " | следующее ТО: "
                                              + modelData.next_service_hours + " м/ч"
                                        color: "#66756c"
                                        font.pixelSize: 11
                                    }
                                }
                                Item { Layout.fillWidth: true }
                                Label {
                                    text: modelData.remaining_hours + " м/ч"
                                    color: page.statusColor(modelData.status)
                                    font.bold: true
                                }
                                Label {
                                    text: modelData.status
                                    color: page.statusColor(modelData.status)
                                    font.bold: true
                                    Layout.preferredWidth: 95
                                    horizontalAlignment: Text.AlignHCenter
                                }
                            }
                        }
                    }
                }
            }
            Item { Layout.preferredHeight: 8 }
        }
    }

    FolderDialog {
        id: folderDialog
        title: "Выберите папку для экспорта"
        onAccepted: page.controller.exportData(selectedFolder.toString())
    }
}
