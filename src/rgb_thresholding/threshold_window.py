import logging
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from colorama import Fore, Style

from rgb_thresholding.limits import (
    CHANNELS,
    LIMITS_PATH,
    build_limits,
    get_bounds,
    load_limits,
    save_limits,
)

logger = logging.getLogger(__name__)

# One (low, high) pair per channel, shared by both color models.
TRACKBARS = (
    ("LOW B/H", "HIGH B/H"),
    ("LOW G/S", "HIGH G/S"),
    ("LOW R/V", "HIGH R/V"),
)

CHANNEL_COLORS = {
    "B": Fore.BLUE,
    "G": Fore.GREEN,
    "R": Fore.RED,
    "H": Fore.CYAN,
    "S": Fore.MAGENTA,
    "V": Fore.LIGHTBLUE_EX,
}


class ThresholdWindow:
    window_name = "Color Segmenter"

    def __init__(self, limits_path: Path = LIMITS_PATH) -> None:
        self.limits_path = limits_path
        self.printed_parameters: dict[str, Any] | None = None

    def create_trackbars(self) -> None:
        cv2.namedWindow(self.window_name)
        cv2.moveWindow(self.window_name, 0, 0)
        for names in TRACKBARS:
            for name in names:
                # Values are polled every frame, so the callback has nothing to do.
                cv2.createTrackbar(name, self.window_name, 0, 255, lambda _: None)

    def is_open(self) -> bool:
        return cv2.getWindowProperty(self.window_name, cv2.WND_PROP_VISIBLE) >= 1

    def read_parameters(self, mode: str) -> dict[str, Any]:
        mins, maxs = [], []
        for low_name, high_name in TRACKBARS:
            low = cv2.getTrackbarPos(low_name, self.window_name)
            high = cv2.getTrackbarPos(high_name, self.window_name)
            if high < low:
                high = low
                cv2.setTrackbarPos(high_name, self.window_name, high)
            mins.append(low)
            maxs.append(high)
        return build_limits(mode, mins, maxs)

    def show(self, image: np.ndarray, parameters: dict[str, Any]) -> None:
        """Show the mask and the masked image, and print changed thresholds."""
        if parameters != self.printed_parameters:
            self._print_parameters(parameters)
            self.printed_parameters = parameters

        mask = cv2.inRange(image, *get_bounds(parameters))
        masked_image = cv2.bitwise_and(image, image, mask=mask)
        mask_bgr = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
        cv2.imshow(self.window_name, np.concatenate((mask_bgr, masked_image), axis=1))

    def load_saved_limits(self, mode: str) -> str:
        """Move the trackbars to the saved limits and return their color model."""
        parameters = load_limits(self.limits_path)
        if parameters is None:
            return mode

        mins, maxs = get_bounds(parameters)
        for (low_name, high_name), low, high in zip(TRACKBARS, mins, maxs):
            cv2.setTrackbarPos(low_name, self.window_name, int(low))
            cv2.setTrackbarPos(high_name, self.window_name, int(high))
        logger.info("Loaded saved %s limits", parameters["mode"])
        return parameters["mode"]

    def handle_key(self, key: int, mode: str, parameters: dict[str, Any]) -> str | None:
        """Act on a key press. Return the color model to use, or None to exit."""
        if key == ord("w"):
            save_limits(parameters, self.limits_path)
        elif key == ord("q"):
            return self.load_saved_limits(mode)
        elif key == ord("m"):
            logger.info("HSV mode on")
            return "HSV"
        elif key == ord("n"):
            logger.info("RGB mode on")
            return "RGB"
        elif key == ord("e"):
            return None
        return mode

    def _print_parameters(self, parameters: dict[str, Any]) -> None:
        print("\nNew threshold defined by:")
        for channel in CHANNELS[parameters["mode"]]:
            color = CHANNEL_COLORS[channel]
            limit = parameters["limits"][channel]
            print(
                f"{color}TH_{channel}_min = {Style.RESET_ALL}{limit['min']}"
                f"{color}, TH_{channel}_max = {Style.RESET_ALL}{limit['max']}"
            )
