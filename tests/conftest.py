import numpy as np
import pytest


@pytest.fixture
def color_image() -> np.ndarray:
    """A BGR image with a blue, a green and a red 20x20 block."""
    image = np.zeros((20, 60, 3), np.uint8)
    image[:, 0:20] = (255, 0, 0)
    image[:, 20:40] = (0, 255, 0)
    image[:, 40:60] = (0, 0, 255)
    return image
