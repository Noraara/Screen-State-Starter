# Write a custom detector

Start with [the status panel](../examples/status-panel/README.md). A solid button is one color component. A panel with text across it can break into disconnected bands. The [panel recipe](../examples/panel_detector.py) measures color coverage row by row, bridges short gaps, and returns full-image boxes.

The recipe demonstrates a separate Python function that can live in your own application. It uses the public `Region`, `Box`, and `color_mask` types and functions. Run it with a screenshot and a panel color:

```text
python examples/panel_detector.py src/screen_state_starter/demo_data/screenshot.png 23 38 58
```

For a screen state made up of several elements, combine labels in Python. For example, use both demo rules to recognize editable preferences:

```python
from screen_state_starter import detect, load_image, load_rules

image = load_image("src/screen_state_starter/demo_data/screenshot.png")
rules = load_rules("src/screen_state_starter/demo_data/rules.json")
labels = {hit.label for hit in detect(image, rules).detections}
state = "editable-preferences" if {"Save changes", "Settings rail"} <= labels else "unknown"
```

Test with at least one valid screenshot and one plausible lookalike. Keep the rules and examples together so you can run both after a UI or detector change.
