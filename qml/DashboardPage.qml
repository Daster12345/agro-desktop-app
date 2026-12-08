import QtQuick
import QtQuick.Controls
import QtQuick.Layouts


Item {
    id: page

    property var controller
    property var statistics: ({})
    property var serviceItems: []

    function value(name) {
        return statistics && statistics[name] !== undefined
               ? statistics[name]
               : 0
    }

    function refresh() {
        if (!controller)
            return

        statistics = controller.dashboard()
        serviceItems = controller.serviceStatuses()
    }

    function statusColor(status) {
        if (status === "Просрочено")
            return "#dc2626"
        if (status === "Скоро")
            return "#d97706"
        return "#2f855a"
    }

    onVisibleChanged: {
        if (visible)
            Qt.callLater(refresh)
    }

    component SummaryCard: Rectangle {
        property string caption: ""
        property string cardValue: "0"
        property color accentColor: "#2f855a"

        Layout.fillWidth: true
        Layout.preferredHeight: 112
        color: "#ffffff"
        radius: 10
        border.color: "#dfe7e2"

        Rectangle {
            width: 5
            radius: 3
            color: parent.accentColor
            anchors.left: parent.left
            anchors.top: parent.top
            anchors.bottom: parent.bottom
        }

        Column {
            anchors.left: parent.left
            anchors.leftMargin: 20
            anchors.verticalCenter: parent.verticalCenter
            spacing: 7

            Label {
                text: parent.parent.caption
                color: "#66756c"
                font.pixelSize: 13
            }

            Label {
                text: parent.parent.cardValue
                color: "#17211b"
                font.pixelSize: 27
                font.bold: true
            }
        }
    }

    ScrollView {
        id: scrollView

        anchors.fill: parent
        anchors.margins: 24
        contentWidth: availableWidth
        clip: true

        ColumnLayout {
            width: scrollView.availableWidth
            spacing: 18

            RowLayout {
                Layout.fillWidth: true

                ColumnLayout {
                    spacing: 2

                    Label {
                        text: "Состояние парка"
                        color: "#17211b"
                        font.pixelSize: 18
                        font.bold: true
                    }

                    Label {
                        text: "Краткая сводка по технике и обслуживанию"
                        color: "#66756c"
                        font.pixelSize: 13
                    }
                }

                Item {
                    Layout.fillWidth: true
                }

                Button {
                    text: "Загрузить демоданные"
                    onClicked: page.controller.loadDemoData()
                }

                Button {
                    text: "Обновить"
                    onClicked: page.refresh()
                }
            }

            GridLayout {
                Layout.fillWidth: true
                columns: 3
                columnSpacing: 14
                rowSpacing: 14

                SummaryCard {
                    caption: "Всего техники"
                    cardValue: String(page.value("total_equipment"))
                    accentColor: "#2f855a"
                }

                SummaryCard {
                    caption: "Исправна"
                    cardValue: String(page.value("working"))
                    accentColor: "#2f855a"
                }

                SummaryCard {
                    caption: "Требует обслуживания"
                    cardValue: String(page.value("needs_service"))
                    accentColor: "#2f855a"
                }

                SummaryCard {
                    caption: "В ремонте"
                    cardValue: String(page.value("in_repair"))
                    accentColor: "#64748b"
                }

                SummaryCard {
                    caption: "Просрочено ТО"
                    cardValue: String(page.value("overdue_service"))
                    accentColor: "#dc2626"
                }

                SummaryCard {
                    caption: "Расходы на ТО"
                    cardValue: Number(page.value("total_maintenance_cost"))
                               .toLocaleString(Qt.locale("ru_RU"), "f", 2)
                               + " руб."
                    accentColor: "#2f855a"
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: serviceColumn.implicitHeight + 42
                color: "#ffffff"
                radius: 10
                border.color: "#dfe7e2"

                ColumnLayout {
                    id: serviceColumn

                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.top: parent.top
                    anchors.margins: 20
                    spacing: 10

                    Label {
                        text: "Ближайшее техническое обслуживание"
                        color: "#17211b"
                        font.pixelSize: 17
                        font.bold: true
                    }

                    Label {
                        visible: page.serviceItems.length === 0
                        text: "Техника пока не добавлена."
                        color: "#66756c"
                        Layout.topMargin: 8
                    }

                    Repeater {
                        model: page.serviceItems.slice(0, 5)

                        delegate: Rectangle {
                            required property var modelData

                            Layout.fillWidth: true
                            Layout.preferredHeight: 58
                            color: "#f7faf8"
                            radius: 7
                            border.color: "#e2e8e4"

                            RowLayout {
                                anchors.fill: parent
                                anchors.leftMargin: 14
                                anchors.rightMargin: 14
                                spacing: 12

                                ColumnLayout {
                                    spacing: 2

                                    Label {
                                        text: modelData.name
                                        color: "#17211b"
                                        font.bold: true
                                    }

                                    Label {
                                        text: modelData.inventory_number
                                              + " | текущее значение: "
                                              + modelData.current_hours
                                              + " м/ч"
                                        color: "#66756c"
                                        font.pixelSize: 12
                                    }
                                }

                                Item {
                                    Layout.fillWidth: true
                                }

                                Label {
                                    text: modelData.remaining_hours > 0
                                          ? "Осталось "
                                            + modelData.remaining_hours
                                            + " м/ч"
                                          : "Просрочено на "
                                            + Math.abs(modelData.remaining_hours)
                                            + " м/ч"
                                    color: page.statusColor(modelData.status)
                                    font.bold: true
                                }

                                Rectangle {
                                    Layout.preferredWidth: 104
                                    Layout.preferredHeight: 28
                                    radius: 14
                                    color: page.statusColor(modelData.status)

                                    Label {
                                        anchors.centerIn: parent
                                        text: modelData.status
                                        color: "white"
                                        font.pixelSize: 11
                                        font.bold: true
                                    }
                                }
                            }
                        }
                    }
                }
            }

            Item {
                Layout.preferredHeight: 10
            }
        }
    }
}
