import logging
from importlib.resources import files
from pathlib import Path

import cv2
import easygui
import numpy as np

logger = logging.getLogger(__name__)

BUNDLED_IMAGE = Path(str(files("rgb_thresholding"))) / "resources/colors.png"


def read_image(path: Path) -> np.ndarray | None:
    # cv2.imread fails on non-ASCII paths on Windows, so read the bytes ourselves.
    try:
        data = np.fromfile(path, dtype=np.uint8)
    except OSError:
        return None
    if data.size == 0:
        return None
    return cv2.imdecode(data, cv2.IMREAD_COLOR)


def write_image(path: Path, image: np.ndarray) -> bool:
    try:
        success, data = cv2.imencode(path.suffix, image)
        if success:
            path.write_bytes(data.tobytes())
    except (cv2.error, OSError):
        return False
    return success


def load_bundled_image() -> np.ndarray:
    image = read_image(BUNDLED_IMAGE)
    if image is None:
        raise FileNotFoundError(f"Bundled image is missing or broken: {BUNDLED_IMAGE}")
    return image


class ImageSource:
    """Provide frames from a chosen picture or from the webcam."""

    def __init__(self, picture: np.ndarray | None = None) -> None:
        self.picture = picture
        self.camera: cv2.VideoCapture | None = None
        self.camera_failing = False

    def get_picture(self) -> np.ndarray:
        if self.picture is None:
            self.picture = self._select_picture()
        return self.picture

    def get_webcam_frame(self) -> np.ndarray:
        if self.camera is None:
            self.camera = cv2.VideoCapture(0)
            if not self.camera.isOpened():
                logger.warning("No webcam found, using %s instead", BUNDLED_IMAGE.name)

        if self.camera.isOpened():
            success, frame = self.camera.read()
            if success:
                if self.camera_failing:
                    logger.info("Webcam is delivering frames again")
                    self.camera_failing = False
                return frame
            if not self.camera_failing:
                logger.warning(
                    "Webcam returned no frame, showing %s and retrying",
                    BUNDLED_IMAGE.name,
                )
                self.camera_failing = True

        if self.picture is None:
            self.picture = load_bundled_image()
        return self.picture

    def release(self) -> None:
        if self.camera is not None:
            self.camera.release()
            self.camera = None

    def _select_picture(self) -> np.ndarray:
        path = easygui.fileopenbox(
            title="Select image file",
            default="*.png",
            filetypes=["*.png", "*.jpg", "*.bmp"],
        )
        if path:
            image = read_image(Path(path))
            if image is not None:
                return image
            logger.warning("Could not read the selected image")
        else:
            logger.warning("No file selected")
        logger.warning("Using the bundled %s instead", BUNDLED_IMAGE.name)
        return load_bundled_image()
