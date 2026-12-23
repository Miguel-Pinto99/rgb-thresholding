import logging
import sys

import cv2

from functions.display import has_display
from functions.get_data import ImageSource
from functions.image_processing import prepare_image
from gui.adjust_threshold import ThresholdWindow
from gui.select_parameters import select_parameters

logger = logging.getLogger(__name__)


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    if not has_display():
        logger.error("No display available, this application needs a desktop session")
        return 1

    mode, source = select_parameters()
    window = ThresholdWindow()
    window.create_trackbars()
    images = ImageSource()
    get_image = images.get_webcam_frame if source == "WebCam" else images.get_picture

    try:
        while True:
            image = get_image()
            if mode == "HSV":
                image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            image = prepare_image(image)

            parameters = window.read_parameters(mode)
            window.show(image, parameters)
            cv2.imshow("Output image", image)
            key = cv2.waitKey(1)

            # Reading the trackbars of a closed window raises, so stop here.
            if not window.is_open():
                break
            next_mode = window.handle_key(key, mode, parameters)
            if next_mode is None:
                break
            mode = next_mode
    finally:
        images.release()
        cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    sys.exit(main())
