"""Read, write and apply the thresholds stored in limits.json."""

import json
import logging
from importlib.resources import files
from pathlib import Path
from typing import Any

import cv2
import numpy as np

logger = logging.getLogger(__name__)

# The user's own limits live in the folder the command is run from. Until they are
# saved there, the sample shipped with the package is used.
LIMITS_PATH = Path("limits.json")
SAMPLE_LIMITS_PATH = Path(str(files("rgb_thresholding"))) / "resources/limits.json"

# Channel names in the order OpenCV stores them (BGR, not RGB).
CHANNELS = {"RGB": ("B", "G", "R"), "HSV": ("H", "S", "V")}


def build_limits(mode: str, mins: list[int], maxs: list[int]) -> dict[str, Any]:
    limits = {
        channel: {"min": low, "max": high}
        for channel, low, high in zip(CHANNELS[mode], mins, maxs)
    }
    return {"limits": limits, "mode": mode}


def get_bounds(parameters: dict[str, Any]) -> tuple[np.ndarray, np.ndarray]:
    channels = CHANNELS[parameters["mode"]]
    mins = np.array([parameters["limits"][channel]["min"] for channel in channels])
    maxs = np.array([parameters["limits"][channel]["max"] for channel in channels])
    return mins, maxs


def save_limits(parameters: dict[str, Any], path: Path = LIMITS_PATH) -> bool:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(parameters), encoding="utf-8")
    except OSError as error:
        logger.error("Could not write limits to %s: %s", path, error)
        return False
    logger.info("Limits written to %s", path.resolve())
    return True


def load_limits(path: Path = LIMITS_PATH) -> dict[str, Any] | None:
    """Return the saved limits, or None (with a logged reason) if unusable."""
    if path == LIMITS_PATH and not path.exists():
        logger.info("No %s here, using the sample limits", path)
        path = SAMPLE_LIMITS_PATH
    try:
        parameters = json.loads(path.read_text(encoding="utf-8"))
        mins, maxs = get_bounds(parameters)
    except FileNotFoundError:
        logger.warning("No saved limits: %s does not exist", path)
    except (OSError, ValueError, KeyError, TypeError) as error:
        logger.warning("Invalid limits file %s: %r", path, error)
    else:
        values = [*mins.tolist(), *maxs.tolist()]
        if all(type(value) is int and 0 <= value <= 255 for value in values):
            return parameters
        logger.warning("Invalid limits file %s: values must be 0-255 integers", path)
    return None


def apply_limits(
    image: np.ndarray, parameters: dict[str, Any]
) -> tuple[np.ndarray, np.ndarray]:
    """Threshold a BGR image and return the mask and the masked BGR image."""
    hsv = parameters["mode"] == "HSV"
    if hsv:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    mask = cv2.inRange(image, *get_bounds(parameters))
    # Opening drops noise pixels, closing fills small holes. The kernel size is odd
    # because an even one shifts the mask by a pixel on each operation.
    kernel = np.ones((3, 3), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    masked_image = cv2.bitwise_and(image, image, mask=mask)
    if hsv:
        masked_image = cv2.cvtColor(masked_image, cv2.COLOR_HSV2BGR)
    return mask, masked_image
