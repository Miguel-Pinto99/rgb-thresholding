import logging
import os
import sys

from screeninfo import get_monitors
from screeninfo.common import ScreenInfoError

logger = logging.getLogger(__name__)

DEFAULT_SCREEN_SIZE = (1920, 1080)


def has_display() -> bool:
    # On Linux, Qt aborts the whole process without a display, so check first.
    if sys.platform.startswith("linux"):
        return bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))
    return True


def get_screen_size() -> tuple[int, int]:
    try:
        monitor = get_monitors()[0]
    except (ScreenInfoError, IndexError) as error:
        logger.warning(
            "No monitor detected (%r), assuming %dx%d", error, *DEFAULT_SCREEN_SIZE
        )
        return DEFAULT_SCREEN_SIZE
    return monitor.width, monitor.height
