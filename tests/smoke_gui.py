"""Open the real Qt and OpenCV windows, close them by itself and exit.

Needs a display (xvfb in CI) and never opens a real webcam.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import cv2
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QComboBox, QPushButton

import rgb_thresholding


class NoCamera:
    def isOpened(self):
        return False

    def release(self):
        pass


def choose_webcam() -> None:
    for window in QApplication.instance().topLevelWidgets():
        if window.isVisible():
            window.findChildren(QComboBox)[1].setCurrentText("WebCam")
            window.findChild(QPushButton).click()


real_wait_key = cv2.waitKey
keys = iter([-1, -1, ord("m"), -1, ord("n"), -1, ord("q"), -1, ord("e")])


def scripted_wait_key(delay: int) -> int:
    real_wait_key(50)
    return next(keys)


cv2.VideoCapture = lambda index: NoCamera()
cv2.waitKey = scripted_wait_key

real_exec = QApplication.exec


def exec_and_choose(*args) -> int:
    QTimer.singleShot(500, choose_webcam)
    return real_exec()


# Let the application create its own QApplication, as it does for a user.
QApplication.exec = exec_and_choose
exit_code = rgb_thresholding.main()
if next(keys, None) is not None:
    sys.exit("The application stopped before the last scripted key")
sys.exit(exit_code)
