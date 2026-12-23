#!/usr/bin/env python3
"""Apply the saved limits to an image and show the result."""

import logging
import sys

import cv2
import numpy as np

from functions.display import has_display
from functions.get_data import BUNDLED_IMAGE, read_image
from functions.limits import apply_limits, load_limits

logger = logging.getLogger(__name__)

# Change this to apply the limits to another image.
IMAGE_PATH = BUNDLED_IMAGE


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    parameters = load_limits()
    if parameters is None:
        logger.error("Run rgb_thresholding.py and press 'w' to save the limits first")
        return 1

    image = read_image(IMAGE_PATH)
    if image is None:
        logger.error("Could not read image %s", IMAGE_PATH)
        return 1

    mask, masked_image = apply_limits(image, parameters)
    logger.info(
        "%d of %d pixels are within the limits", np.count_nonzero(mask), mask.size
    )

    if not has_display():
        logger.warning("No display available, not showing the result")
        return 0

    mask_bgr = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
    cv2.imshow("Image", np.concatenate((masked_image, mask_bgr), axis=1))
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    sys.exit(main())
