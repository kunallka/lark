/* Lark Calamares slideshow. */
import QtQuick 2.0;
import calamares.slideshow 1.0;

Presentation {
    id: presentation

    Timer {
        interval: 12000
        repeat: true
        running: true
        onTriggered: presentation.goToNextSlide()
    }

    Slide {
        Image {
            id: image1
            source: "slide1.png"
            width: 420; height: 252
            fillMode: Image.PreserveAspectFit
            anchors.centerIn: parent
        }
        Text {
            anchors.horizontalCenter: image1.horizontalCenter
            anchors.top: image1.bottom
            anchors.topMargin: 12
            width: 560
            wrapMode: Text.WordWrap
            horizontalAlignment: Text.AlignHCenter
            color: "#0B1F26"
            text: qsTr("Welcome to Lark.<br/>A lighter way to use your laptop.")
        }
    }

    Slide {
        Image {
            id: image2
            source: "slide2.png"
            width: 420; height: 252
            fillMode: Image.PreserveAspectFit
            anchors.centerIn: parent
        }
        Text {
            anchors.horizontalCenter: image2.horizontalCenter
            anchors.top: image2.bottom
            anchors.topMargin: 12
            width: 560
            wrapMode: Text.WordWrap
            horizontalAlignment: Text.AlignHCenter
            color: "#0B1F26"
            text: qsTr("Built for this laptop's hardware.<br/>Quiet, cool, and ready for everyday work.")
        }
    }

    Slide {
        Image {
            id: image3
            source: "slide3.png"
            width: 420; height: 252
            fillMode: Image.PreserveAspectFit
            anchors.centerIn: parent
        }
        Text {
            anchors.horizontalCenter: image3.horizontalCenter
            anchors.top: image3.bottom
            anchors.topMargin: 12
            width: 560
            wrapMode: Text.WordWrap
            horizontalAlignment: Text.AlignHCenter
            color: "#0B1F26"
            text: qsTr("Keep Windows or replace it.<br/>Back up your files before you begin.")
        }
    }

    Slide {
        Image {
            id: image4
            source: "slide4.png"
            width: 420; height: 252
            fillMode: Image.PreserveAspectFit
            anchors.centerIn: parent
        }
        Text {
            anchors.horizontalCenter: image4.horizontalCenter
            anchors.top: image4.bottom
            anchors.topMargin: 12
            width: 560
            wrapMode: Text.WordWrap
            horizontalAlignment: Text.AlignHCenter
            color: "#0B1F26"
            text: qsTr("Restart, sign in, and open Lark Center.<br/>Wi-Fi, sound, updates, and apps are ready.")
        }
    }
}
