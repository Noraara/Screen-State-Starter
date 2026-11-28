import json
from dataclasses import replace
from pathlib import Path

import cv2
import numpy as np
import pytest

from screen_state_starter import Box, Region, Rule, detect
from screen_state_starter.demo import load_demo
from screen_state_starter.detection import MAX_REJECTED

EXPECTED = Path(__file__).resolve().parents[1] / "examples" / "status-panel" / "expected.json"


def test_demo_matches_recorded_boxes():
    image, rules = load_demo()
    assert detect(image, rules).to_dict() == json.loads(EXPECTED.read_text(encoding="utf-8"))


def test_lookalike_explains_both_rejections():
    image, rules = load_demo(lookalike=True)
    result = detect(image, rules, debug=True)
    assert not result.detections
    rectangle, border = result.diagnostics
    assert "Width" in rectangle.rejections[0].reason
    assert "Thickness" in border.rejections[0].reason


@pytest.mark.parametrize("size", [(450, 270), (1350, 810), (900, 720)])
def test_detections_scale_with_screenshot(size):
    image, rules = load_demo()
    resized = cv2.resize(image, size, interpolation=cv2.INTER_NEAREST)
    original = detect(image, rules).detections
    hits = detect(resized, rules).detections
    assert [hit.label for hit in hits] == [hit.label for hit in original]
    for actual, before in zip(hits, original):
        x_ratio, y_ratio = size[0] / image.shape[1], size[1] / image.shape[0]
        assert actual.box.x == pytest.approx(before.box.x * x_ratio, abs=1)
        assert actual.box.y == pytest.approx(before.box.y * y_ratio, abs=1)
        assert actual.box.width == pytest.approx(before.box.width * x_ratio, abs=1)
        assert actual.box.height == pytest.approx(before.box.height * y_ratio, abs=1)


def test_crop_reports_full_image_coordinates_and_rgb_order():
    image = np.zeros((100, 200, 3), dtype=np.uint8)
    image[47:57, 143:170] = (230, 42, 10)
    image[30:40, 140:180] = (10, 42, 230)
    image[45:57, 10:36] = (230, 42, 10)
    rule = Rule("red", (230, 42, 10), region=Region(0.60, 0.25, 0.98, 0.65), tolerance=0)
    assert [hit.box for hit in detect(image, [rule]).detections] == [Box(143, 47, 27, 10)]


def test_horizontal_border_and_coverage():
    image = np.zeros((100, 200, 3), dtype=np.uint8)
    image[40:53, 50:110] = 200
    image[64:66, 42:155] = 200
    rule = Rule("rail", (200, 200, 200), kind="border", orientation="horizontal", min_span=0.3)
    result = detect(image, [rule], debug=True)
    assert result.detections[0].box == Box(42, 64, 113, 2)
    assert result.diagnostics[0].rejections[0].reason.startswith("Thickness")
    image[65, 43:154] = 0
    result = detect(image, [replace(rule, min_coverage=0.9)], debug=True)
    assert not result.detections
    assert any(item.reason.startswith("Coverage") for item in result.diagnostics[0].rejections)


def test_debug_cap_and_no_match():
    image = np.zeros((100, 100, 3), dtype=np.uint8)
    image[::4, ::4] = 255
    rule = Rule("white", (255, 255, 255))
    report = detect(image, [rule], debug=True).diagnostics[0]
    assert report.rejected_count == 625
    assert len(report.rejections) == MAX_REJECTED
    empty = detect(np.zeros_like(image), [rule], debug=True)
    assert not empty.detections
    assert empty.diagnostics[0].matched_pixels == 0


@pytest.mark.parametrize("bad", [np.zeros((3, 4), dtype=np.uint8), np.zeros((0, 4, 3), dtype=np.uint8),
                                 np.zeros((3, 4, 3), dtype=np.float32)])
def test_bad_api_image(bad):
    with pytest.raises(ValueError, match="RGB image"):
        detect(bad, [])


def test_pixel_region_round_trip_and_subpixel_crop():
    assert Region(8 / 67, 7 / 37, 42 / 67, 20 / 37).pixels(67, 37) == Box(8, 7, 34, 13)
    assert Region(0.99999, 0.99999, 1, 1).pixels(2, 5) == Box(1, 4, 1, 1)
