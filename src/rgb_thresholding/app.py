"""Pick RGB or HSV thresholds on a webcam feed or an image."""

import argparse
import logging
import sys
from pathlib import Path

import cv2

from rgb_thresholding.display import has_display
from rgb_thresholding.image_processing import prepare_image
from rgb_thresholding.image_source import ImageSource, read_image
from rgb_thresholding.source_dialog import ask_mode_and_source
from rgb_thresholding.threshold_window import ThresholdWindow

logger = logging.getLogger(__name__)


def parse_arguments(arguments: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Without --image or --webcam, a window asks for the source and mode.",
    )
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--image", type=Path, help="use this image")
    source.add_argument("--webcam", action="store_true", help="use the webcam")
    parser.add_argument(
        "--mode",
        choices=["RGB", "HSV"],
        help="color model, with --image or --webcam (default: RGB)",
    )
    options = parser.parse_args(arguments)
    if options.mode and not (options.image or options.webcam):
        parser.error("--mode needs --image or --webcam")
    return options


def main(arguments: list[str] | None = None) -> int:
    options = parse_arguments(arguments)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    if not has_display():
        logger.error("No display available, this application needs a desktop session")
        return 1

    picture = None
    if options.image:
        picture = read_image(options.image)
        if picture is None:
            logger.error("Could not read image %s", options.image)
            return 1

    if options.image or options.webcam:
        mode = options.mode or "RGB"
        source = "WebCam" if options.webcam else "Picture"
    else:
        mode, source = ask_mode_and_source()
    window = ThresholdWindow()
    window.create_trackbars()
    images = ImageSource(picture)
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
