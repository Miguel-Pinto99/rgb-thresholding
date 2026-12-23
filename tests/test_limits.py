import numpy as np
import pytest

from rgb_thresholding.limits import (
    LIMITS_PATH,
    SAMPLE_LIMITS_PATH,
    apply_limits,
    build_limits,
    load_limits,
    save_limits,
)


@pytest.mark.parametrize("mode", ["RGB", "HSV"])
def test_round_trip(tmp_path, mode):
    path = tmp_path / "missing_folder" / "limits.json"
    parameters = build_limits(mode, [1, 2, 3], [100, 150, 200])

    assert save_limits(parameters, path)
    assert load_limits(path) == parameters


def test_missing_file(tmp_path, caplog):
    assert load_limits(tmp_path / "limits.json") is None
    assert "does not exist" in caplog.text


@pytest.mark.parametrize(
    "content",
    [
        "",
        "not json",
        "[]",
        '{"mode": "CMYK", "limits": {}}',
        '{"mode": "RGB", "limits": {"B": {"min": 0, "max": 1}}}',
        (
            '{"mode": "HSV", "limits": {"H": {"min": "0", "max": 1}, '
            '"S": {"min": 0, "max": 1}, "V": {"min": 0, "max": 1}}}'
        ),
        (
            '{"mode": "RGB", "limits": {"B": {"min": 0, "max": 999}, '
            '"G": {"min": 0, "max": 1}, "R": {"min": 0, "max": 1}}}'
        ),
    ],
)
def test_invalid_file(tmp_path, caplog, content):
    path = tmp_path / "limits.json"
    path.write_text(content)

    assert load_limits(path) is None
    assert "Invalid limits file" in caplog.text


def test_save_reports_unwritable_path(tmp_path):
    assert not save_limits(build_limits("RGB", [0, 0, 0], [1, 1, 1]), tmp_path)


def test_bundled_limits_file_is_valid():
    assert load_limits(SAMPLE_LIMITS_PATH) is not None


def test_saved_limits_replace_the_sample():
    assert load_limits() == load_limits(SAMPLE_LIMITS_PATH)

    parameters = build_limits("RGB", [1, 2, 3], [4, 5, 6])
    assert save_limits(parameters)

    assert LIMITS_PATH.is_file()
    assert load_limits() == parameters


def test_apply_rgb_limits_keeps_only_blue(color_image):
    parameters = build_limits("RGB", [200, 0, 0], [255, 50, 50])

    mask, masked_image = apply_limits(color_image, parameters)

    assert np.all(mask[:, :20] == 255)
    assert np.all(mask[:, 20:] == 0)
    assert np.array_equal(masked_image[:, :20], color_image[:, :20])
    assert not masked_image[:, 20:].any()


def test_apply_hsv_limits_keeps_only_green(color_image):
    parameters = build_limits("HSV", [50, 200, 200], [70, 255, 255])

    mask, masked_image = apply_limits(color_image, parameters)

    assert np.all(mask[:, 20:40] == 255)
    assert np.count_nonzero(mask) == 20 * 20
    assert np.array_equal(masked_image[:, 20:40], color_image[:, 20:40])
