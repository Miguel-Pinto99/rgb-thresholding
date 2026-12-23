import os
import sys

from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


def create_application() -> QApplication:
    # On Linux, importing cv2 points Qt at OpenCV's own plugins, which PySide6
    # cannot load. OpenCV still needs the variable for its windows, so restore it.
    opencv_plugins = None
    if sys.platform.startswith("linux"):
        opencv_plugins = os.environ.pop("QT_QPA_PLATFORM_PLUGIN_PATH", None)
    try:
        return QApplication(sys.argv)
    finally:
        if opencv_plugins is not None:
            os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = opencv_plugins


def ask_mode_and_source() -> tuple[str, str]:
    """Ask for the color model and image source in a Qt window."""
    app = QApplication.instance() or create_application()
    window = QMainWindow()
    window.setWindowTitle("Image thresholding")
    window.setGeometry(100, 100, 400, 200)

    central_widget = QWidget()
    window.setCentralWidget(central_widget)
    layout = QVBoxLayout(central_widget)

    mode_combo = QComboBox()
    mode_combo.addItems(["RGB", "HSV"])
    source_combo = QComboBox()
    source_combo.addItems(["Picture", "WebCam"])

    layout.addWidget(QLabel("Mode:"))
    layout.addWidget(mode_combo)
    layout.addWidget(QLabel("Source:"))
    layout.addWidget(source_combo)

    button = QPushButton("Select")
    button.clicked.connect(window.close)
    layout.addWidget(button)

    window.show()
    app.exec()

    return mode_combo.currentText(), source_combo.currentText()
