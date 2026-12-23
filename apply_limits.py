#!/usr/bin/env python3
"""Apply the saved limits to an image and show the result."""

import argparse
import logging
import sys
from pathlib import Path

import cv2
import numpy as np

from functions.display import has_display
from functions.get_data import BUNDLED_IMAGE, read_image, write_image
from functions.limits import apply_limits, load_limits

logger = logging.getLogger(__name__)


def parse_arguments(arguments: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "image",
        nargs="?",
        type=Path,
        default=BUNDLED_IMAGE,
        help="image to use (default: the bundled colors.png)",
    )
    parser.add_argument(
        "-o", "--output", type=Path, help="save the result here instead of showing it"
    )
    return parser.parse_args(arguments)


def main(arguments: list[str] | None = None) -> int:
    options = parse_arguments(arguments)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    parameters = load_limits()
    if parameters is None:
        logger.error("Run rgb_thresholding.py and press 'w' to save the limits first")
        return 1

    image = read_image(options.image)
    if image is None:
        logger.error("Could not read image %s", options.image)
        return 1

    mask, masked_image = apply_limits(image, parameters)
    logger.info(
        "%d of %d pixels are within the limits", np.count_nonzero(mask), mask.size
    )

    if options.output:
        if not write_image(options.output, masked_image):
            logger.error("Could not write %s", options.output)
            return 1
        logger.info("Result saved to %s", options.output)
        return 0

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
