from pathlib import Path
from runpy import run_path
from types import SimpleNamespace

import numpy as np

from screen_state_starter import Box, Region, Rule, detect

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def test_box_center_and_translation():
    box = Box(5, 8, 11, 6)
    assert box.center == (10, 11)
    assert box.translated(-210, 300) == Box(-205, 308, 11, 6)
    assert box.translated(-210, 300).center == (-200, 311)


def test_crop_capture_origin_and_presence_changes(capsys):
    watch = run_path(str(EXAMPLES / "watch_region.py"))["watch"]
    image = np.zeros((50, 100, 3), dtype=np.uint8)
    image[16:26, 40:68] = (99, 219, 176)
    blank = np.zeros_like(image)
    rule = Rule("Button", rgb=(99, 219, 176), region=Region(0.30, 0.20, 0.90, 0.70))
    assert detect(image, [rule]).detections[0].box == Box(40, 16, 28, 10)
    region = (-210, 300, -110, 350)
    frames = iter([image, image, blank, image])

    def grab(requested):
        assert requested == region
        return SimpleNamespace(rgb=next(frames).tobytes(), height=50, width=100, left=-210, top=300)

    watch(SimpleNamespace(grab=grab), region, (rule,), interval=0, frame_limit=4)
    assert capsys.readouterr().out.splitlines() == [
        "Button: present at desktop center (-156, 321)",
        "Button: absent",
        "Button: present at desktop center (-156, 321)",
    ]
