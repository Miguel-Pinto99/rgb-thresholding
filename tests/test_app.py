"""Run the real code paths with a fake camera and no GUI."""

import sys

import cv2
import numpy as np
import pytest
from screeninfo.common import ScreenInfoError

import apply_limits
import rgb_thresholding
from functions import display, get_data, image_processing
from functions.limits import build_limits, load_limits
from gui import adjust_threshold


class FakeCamera:
    def __init__(self, opened, frames=()):
        self.opened = opened
        self.frames = list(frames)
        self.released = False

    def isOpened(self):
        return self.opened

    def read(self):
        frame = self.frames.pop(0) if self.frames else None
        return frame is not None, frame

    def release(self):
        self.released = True


@pytest.fixture
def fake_gui(monkeypatch):
    """Replace the OpenCV window functions with in-memory ones."""
    trackbars, keys, windows = {}, [], {}
    monkeypatch.setattr(cv2, "namedWindow", lambda *args: None)
    monkeypatch.setattr(cv2, "moveWindow", lambda *args: None)
    monkeypatch.setattr(cv2, "destroyAllWindows", lambda: None)
    monkeypatch.setattr(
        cv2,
        "createTrackbar",
        lambda name, window, value, count, callback: trackbars.update({name: value}),
    )
    monkeypatch.setattr(cv2, "getTrackbarPos", lambda name, window: trackbars[name])
    monkeypatch.setattr(
        cv2,
        "setTrackbarPos",
        lambda name, window, value: trackbars.update({name: value}),
    )
    monkeypatch.setattr(
        cv2, "imshow", lambda name, image: windows.update({name: image})
    )
    monkeypatch.setattr(cv2, "waitKey", lambda delay: keys.pop(0) if keys else ord("e"))
    monkeypatch.setattr(cv2, "getWindowProperty", lambda *args: 1.0)
    return trackbars, keys, windows


def use_camera(monkeypatch, camera):
    monkeypatch.setattr(cv2, "VideoCapture", lambda index: camera)


def test_no_webcam_falls_back_to_bundled_image(monkeypatch, caplog):
    use_camera(monkeypatch, FakeCamera(opened=False))
    images = get_data.ImageSource()

    for _ in range(3):
        frame = images.get_webcam_frame()

    assert np.array_equal(frame, get_data.load_bundled_image())
    assert caplog.text.count("No webcam found") == 1


def test_webcam_retries_after_a_lost_frame(monkeypatch, caplog, color_image):
    caplog.set_level("INFO")
    use_camera(monkeypatch, FakeCamera(True, [None, None, color_image]))
    images = get_data.ImageSource()

    images.get_webcam_frame()
    images.get_webcam_frame()

    assert images.get_webcam_frame() is color_image
    assert caplog.text.count("returned no frame") == 1
    assert "delivering frames again" in caplog.text


@pytest.mark.parametrize("selection", [None, "does_not_exist.png"])
def test_unusable_picture_falls_back(monkeypatch, caplog, selection):
    monkeypatch.setattr(get_data.easygui, "fileopenbox", lambda **kwargs: selection)

    image = get_data.ImageSource().get_picture()

    assert np.array_equal(image, get_data.load_bundled_image())
    assert "Using the bundled" in caplog.text


def test_read_image_with_non_ascii_path(tmp_path, color_image):
    path = tmp_path / "imagem_ç_ã.png"
    path.write_bytes(cv2.imencode(".png", color_image)[1].tobytes())

    assert np.array_equal(get_data.read_image(path), color_image)


def test_no_monitor_uses_default_size(monkeypatch, color_image):
    def raise_error():
        raise ScreenInfoError("no monitor")

    monkeypatch.setattr(display, "get_monitors", raise_error)

    assert image_processing.prepare_image(color_image).shape == (655, 960, 3)


def test_keys_save_and_load_limits(fake_gui, tmp_path):
    trackbars, _, _ = fake_gui
    path = tmp_path / "limits.json"
    window = adjust_threshold.ThresholdWindow(path)
    window.create_trackbars()
    trackbars.update({"LOW B/H": 10, "HIGH B/H": 5, "HIGH G/S": 20})

    parameters = window.read_parameters("HSV")
    assert window.handle_key(ord("w"), "HSV", parameters) == "HSV"
    assert load_limits(path) == build_limits("HSV", [10, 0, 0], [10, 20, 0])

    trackbars.update({"LOW B/H": 0, "HIGH G/S": 0})
    # Loading also restores the color model the limits were saved with.
    assert window.handle_key(ord("q"), "RGB", parameters) == "HSV"
    assert trackbars["LOW B/H"] == 10
    assert trackbars["HIGH G/S"] == 20

    assert window.handle_key(ord("m"), "RGB", parameters) == "HSV"
    assert window.handle_key(ord("n"), "HSV", parameters) == "RGB"
    assert window.handle_key(ord("e"), "RGB", parameters) is None


def test_load_key_without_file_keeps_trackbars(fake_gui, tmp_path):
    trackbars, _, _ = fake_gui
    window = adjust_threshold.ThresholdWindow(tmp_path / "limits.json")
    window.create_trackbars()

    assert window.handle_key(ord("q"), "RGB", {}) == "RGB"
    assert set(trackbars.values()) == {0}


@pytest.mark.parametrize("mode", ["RGB", "HSV"])
def test_main_loop_without_webcam(monkeypatch, fake_gui, mode):
    _, keys, windows = fake_gui
    keys.extend([-1, ord("m"), ord("n"), ord("e")])
    camera = FakeCamera(opened=False)
    use_camera(monkeypatch, camera)
    monkeypatch.setattr(rgb_thresholding, "has_display", lambda: True)
    monkeypatch.setattr(rgb_thresholding, "select_parameters", lambda: (mode, "WebCam"))

    assert rgb_thresholding.main([]) == 0
    assert set(windows) == {"Color Segmenter", "Output image"}
    assert camera.released


def test_main_without_display(monkeypatch, caplog):
    monkeypatch.setattr(rgb_thresholding, "has_display", lambda: False)

    assert rgb_thresholding.main([]) == 1
    assert "No display" in caplog.text


def test_apply_limits_script_without_display(monkeypatch, caplog):
    caplog.set_level("INFO")
    monkeypatch.setattr(apply_limits, "has_display", lambda: False)

    assert apply_limits.main([]) == 0
    assert "pixels are within the limits" in caplog.text


def test_apply_limits_script_without_limits(monkeypatch):
    monkeypatch.setattr(apply_limits, "load_limits", lambda: None)

    assert apply_limits.main([]) == 1


def test_linux_without_display_variables(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.delenv("DISPLAY", raising=False)
    monkeypatch.delenv("WAYLAND_DISPLAY", raising=False)

    assert not display.has_display()


def test_apply_limits_saves_the_result(tmp_path, color_image):
    source, output = tmp_path / "in.png", tmp_path / "out.png"
    assert get_data.write_image(source, color_image)
    assert apply_limits.main([str(source), "--output", str(output)]) == 0
    assert get_data.read_image(output).shape == color_image.shape


@pytest.mark.parametrize("name", ["out.unknown", "missing/out.png"])
def test_apply_limits_reports_a_bad_output(tmp_path, name):
    assert apply_limits.main(["--output", str(tmp_path / name)]) == 1


def test_image_option_skips_the_window(monkeypatch, fake_gui, tmp_path, color_image):
    source = tmp_path / "in.png"
    get_data.write_image(source, color_image)
    monkeypatch.setattr(rgb_thresholding, "has_display", lambda: True)
    monkeypatch.setattr(
        rgb_thresholding, "select_parameters", lambda: pytest.fail("window opened")
    )
    assert rgb_thresholding.main(["--image", str(source), "--mode", "HSV"]) == 0


def test_unreadable_image_option(monkeypatch):
    monkeypatch.setattr(rgb_thresholding, "has_display", lambda: True)
    assert rgb_thresholding.main(["--image", "missing.png"]) == 1


def test_mode_needs_a_source():
    with pytest.raises(SystemExit):
        rgb_thresholding.main(["--mode", "HSV"])
