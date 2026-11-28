import json
from dataclasses import replace
from pathlib import Path

import cv2
import numpy as np
import pytest

from screen_state_starter import load_image, load_rules, save_rules
from screen_state_starter.cli import main
from screen_state_starter.demo import load_demo
from screen_state_starter.images import decode_image, png_bytes
from screen_state_starter.rules import parse_rules

EXPECTED = Path(__file__).resolve().parents[1] / "examples" / "status-panel" / "expected.json"


def test_rules_round_trip_and_duplicate_guard(tmp_path):
    _, rules = load_demo()
    path = tmp_path / "règles.json"
    save_rules(path, rules)
    assert load_rules(path) == rules
    original = path.read_bytes()
    with pytest.raises(ValueError, match="Duplicate"):
        save_rules(path, (rules[0], replace(rules[0], label=" save changes ")))
    assert path.read_bytes() == original


@pytest.mark.parametrize("bad", [
    '{"version":true,"rules":[]}',
    '{"version":1,"rules":[{"label":"a","rgb":[true,2,3]}]}',
    '{"version":1,"rules":[{"label":"a","rgb":[1,2,3],"region":{"left":0.8,"right":0.2}}]}',
    '{"version":1,"rules":[{"label":"a","rgb":[1,2,3],"min_fill":NaN}]}',
    '{"version":1,"rules":[{"label":"a","rgb":[1,2,3],"min_flll":0.4}]}',
])
def test_invalid_rules_report_error(bad):
    with pytest.raises(ValueError):
        parse_rules(bad)


def test_jpeg_and_alpha_handling():
    image = np.array([[[0, 0, 255, 0], [255, 0, 0, 255], [0, 0, 255, 128]]], dtype=np.uint8)
    encoded = cv2.imencode(".png", image)[1]
    assert decode_image(encoded.tobytes()).tolist() == [[[255, 255, 255], [0, 0, 255], [255, 127, 127]]]
    rgb = np.full((10, 12, 3), (230, 11, 32), dtype=np.uint8)
    jpeg = cv2.imencode(".jpg", cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))[1]
    assert np.max(np.abs(decode_image(jpeg.tobytes()).astype(int) - rgb)) <= 3


def test_cli_writes_both_formats_and_preserves_input(tmp_path, capsys):
    image, rules = load_demo()
    source = tmp_path / "écran.png"
    source.write_bytes(png_bytes(image))
    config, results, annotated = (tmp_path / name for name in ("test.json", "results.json", "annotated.png"))
    save_rules(config, rules)
    scan = ["scan", str(source), "--rules", str(config)]
    assert main([*scan, "--json", str(results), "--annotate", str(annotated)]) == 0
    assert json.loads(results.read_text(encoding="utf-8")) == json.loads(EXPECTED.read_text(encoding="utf-8"))
    assert load_image(annotated).shape == image.shape
    assert not np.array_equal(load_image(annotated), image)
    with pytest.raises(SystemExit) as err:
        main([*scan, "--annotate", str(source)])
    assert err.value.code == 1
    assert "differ from the screenshot" in capsys.readouterr().err
    assert np.array_equal(load_image(source), image)


def test_cli_unreadable_file_and_zero_matches(tmp_path, capsys):
    assert main(["demo", "--lookalike"]) == 0
    assert json.loads(capsys.readouterr().out)["detections"] == []
    with pytest.raises(SystemExit) as err:
        main(["scan", str(tmp_path / "missing.png"), "--rules", "missing.json"])
    assert err.value.code == 1
    assert "missing.png" in capsys.readouterr().err
