import QtQuick
import QtQuick.Controls
import QtQuick.Layouts


ApplicationWindow {
    id: window

    width: 1280
    height: 800
    minimumWidth: 1000
    minimumHeight: 680
    visible: true
    title: "Приложение для учёта использования сельскохозяйственной техники и планирования её технического обслуживания"
    color: "#f4f7f5"

    palette.window: "#f4f7f5"
    palette.windowText: "#17211b"
    palette.text: "#17211b"
    palette.base: "#ffffff"
    palette.button: "#e5eee8"
    palette.buttonText: "#17211b"
    palette.highlight: "#2f855a"
    palette.highlightedText: "#ffffff"

    property var pageTitles: [
        "Обзор",
        "Техника",
        "Техническое обслуживание",
        "Аналитика",
        "Отчёт по машине",
        "ТО по машине"
    ]

    RowLayout {
        anchors.fill: parent
        spacing: 0

        Rectangle {
            Layout.preferredWidth: 230
            Layout.fillHeight: true
            color: "#173d2b"

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 18
                spacing: 10

                Label {
                    text: "АГРОСЕРВИС"
                    color: "#ffffff"
                    font.pixelSize: 21
                    font.bold: true
                    Layout.bottomMargin: 2
                }

                Label {
                    text: "Учёт и анализ техники"
                    color: "#b9d6c5"
                    font.pixelSize: 13
                    Layout.bottomMargin: 24
                }

                Button {
                    text: "Обзор"
                    Layout.fillWidth: true
                    Layout.preferredHeight: 46
                    onClicked: stack.currentIndex = 0
                    background: Rectangle {
                        radius: 7
                        color: stack.currentIndex === 0
                               ? "#2f855a"
                               : (parent.hovered ? "#24543c" : "transparent")
                    }
                    contentItem: Text {
                        text: parent.text
                        color: "white"
                        font.pixelSize: 15
                        font.bold: stack.currentIndex === 0
                        verticalAlignment: Text.AlignVCenter
                        leftPadding: 12
                    }
                }

                Button {
                    text: "Техника"
                    Layout.fillWidth: true
                    Layout.preferredHeight: 46
                    onClicked: stack.currentIndex = 1
                    background: Rectangle {
                        radius: 7
                        color: stack.currentIndex === 1
                               ? "#2f855a"
                               : (parent.hovered ? "#24543c" : "transparent")
                    }
                    contentItem: Text {
                        text: parent.text
                        color: "white"
                        font.pixelSize: 15
                        font.bold: stack.currentIndex === 1
                        verticalAlignment: Text.AlignVCenter
                        leftPadding: 12
                    }
                }

                Button {
                    text: "Обслуживание"
                    Layout.fillWidth: true
                    Layout.preferredHeight: 46
                    onClicked: stack.currentIndex = 2
                    background: Rectangle {
                        radius: 7
                        color: stack.currentIndex === 2
                               ? "#2f855a"
                               : (parent.hovered ? "#24543c" : "transparent")
                    }
                    contentItem: Text {
                        text: parent.text
                        color: "white"
                        font.pixelSize: 15
                        font.bold: stack.currentIndex === 2
                        verticalAlignment: Text.AlignVCenter
                        leftPadding: 12
                    }
                }

                Button {
                    text: "Аналитика"
                    Layout.fillWidth: true
                    Layout.preferredHeight: 46
                    onClicked: stack.currentIndex = 3
                    background: Rectangle {
                        radius: 7
                        color: stack.currentIndex === 3
                               ? "#2f855a"
                               : (parent.hovered ? "#24543c" : "transparent")
                    }
                    contentItem: Text {
                        text: parent.text
                        color: "white"
                        font.pixelSize: 15
                        font.bold: stack.currentIndex === 3
                        verticalAlignment: Text.AlignVCenter
                        leftPadding: 12
                    }
                }

                                Button {
                    text: "Отчёт по машине"
                    Layout.fillWidth: true
                    Layout.preferredHeight: 46
                    onClicked: stack.currentIndex = 4
                    background: Rectangle {
                        radius: 7
                        color: stack.currentIndex === 4
                               ? "#2f855a"
                               : (parent.hovered ? "#24543c" : "transparent")
                    }
                    contentItem: Text {
                        text: parent.text
                        color: "white"
                        font.pixelSize: 15
                        font.bold: stack.currentIndex === 4
                        verticalAlignment: Text.AlignVCenter
                        leftPadding: 12
                    }
                }

                Button {
                    text: "ТО по машине"
                    Layout.fillWidth: true
                    Layout.preferredHeight: 46
                    onClicked: stack.currentIndex = 5
                    background: Rectangle {
                        radius: 7
                        color: stack.currentIndex === 5
                            ? "#2f855a"
                            : (parent.hovered ? "#24543c" : "transparent")
                    }
                    contentItem: Text {
                        text: parent.text
                        color: "white"
                        font.pixelSize: 15
                        font.bold: stack.currentIndex === 5
                        verticalAlignment: Text.AlignVCenter
                        leftPadding: 12
                    }
                }

                Item {
                    Layout.fillHeight: true
                }
            }
        }

        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 0

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 72
                color: "#ffffff"
                border.color: "#dfe7e2"

                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: 26
                    anchors.rightMargin: 26

                    ColumnLayout {
                        spacing: 2

                        Label {
                            text: window.pageTitles[stack.currentIndex]
                            color: "#17211b"
                            font.pixelSize: 22
                            font.bold: true
                        }

                        Label {
                            text: "Приложение для учёта использования сельскохозяйственной техники и планирования её технического обслуживания"
                            color: "#66756c"
                            font.pixelSize: 12
                        }
                    }

                    Item {
                        Layout.fillWidth: true
                    }
                }
            }

            StackLayout {
                id: stack

                Layout.fillWidth: true
                Layout.fillHeight: true
                currentIndex: 0

                DashboardPage {
                    id: dashboardPage
                    controller: appController
                }

                EquipmentPage {
                    controller: appController
                    model: equipmentModel
                    categories: equipmentCategories
                    statuses: equipmentStatuses
                    categoryFilterValues: categoryFilters
                    statusFilterValues: statusFilters
                    minimumYear: minimumEquipmentYear
                    maximumYear: currentYear
                }

                MaintenancePage {
                    controller: appController
                    model: maintenanceModel
                    equipmentListModel: equipmentModel
                    serviceTypes: maintenanceTypes
                }

                AnalyticsPage {
                    id: analyticsPage
                    controller: appController
                }

                EquipmentReportPage {
                    id: equipmentReportPage
                    controller: appController
                }

                MachineMaintenancePage {
                    id: machineMaintenancePage
                    controller: appController
                    serviceTypes: maintenanceTypes
                }
            }
        }
    }

    Dialog {
        id: messageDialog

        property string messageText: ""

        width: 440
        x: Math.round((window.width - width) / 2)
        y: Math.round((window.height - height) / 2)
        modal: true
        standardButtons: Dialog.Ok
        closePolicy: Popup.CloseOnEscape

        contentItem: Label {
            text: messageDialog.messageText
            color: "#17211b"
            padding: 16
            wrapMode: Text.WordWrap
            font.pixelSize: 14
        }
    }

    Connections {
        target: appController

        function onMessageRequested(title, text) {
            messageDialog.title = title
            messageDialog.messageText = text
            messageDialog.open()
        }

        function onDataChanged() {
            dashboardPage.refresh()
            analyticsPage.refresh()
            equipmentReportPage.refresh()
            machineMaintenancePage.refresh()
        }
    }

}
