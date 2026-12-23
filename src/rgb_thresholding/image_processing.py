import cv2
import numpy as np

from rgb_thresholding.display import get_screen_size


def prepare_image(image: np.ndarray) -> np.ndarray:
    """Resize to fit beside the trackbar window and remove noise."""
    screen_width, screen_height = get_screen_size()
    size = (round(screen_width / 2), round(screen_height / 1.65))
    image = cv2.resize(image, size)

    kernel = np.ones((2, 2), np.uint8)
    image = cv2.morphologyEx(image, cv2.MORPH_OPEN, kernel)
    return cv2.morphologyEx(image, cv2.MORPH_CLOSE, kernel)
