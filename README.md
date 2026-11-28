# Screen State Starter

**Find UI elements on screen and get coordinates your Python code can use.**

Screen State Starter is a Python framework for building macros, UI tests, and screen analysis tools. Describe an element by its color, shape, and where it usually appears. Give the framework a screenshot or live frame and it returns named matches, bounding boxes, and center points. When a candidate fails a rule, diagnostics show which check it failed.

![Sample settings screen with boxes around the Save changes button and blue settings rail](examples/status-panel/preview.png)

The demo finds a button and a thin rail on a sample settings screen. A second screenshot uses the same colors for a square and a wide stripe so you can see why the rules reject them. [Worked example and expected results](examples/status-panel/README.md)

## Quick start

From the repository root, use a virtual environment with Python 3.11 or newer.

```text
python -m pip install .
python examples/detect_button.py
```

The example finds the **Save changes** button and prints its location in the screenshot.

```text
Save changes: Box(x=629, y=367, width=171, height=49), center=(714, 391)
```

## Use it in your own project

The demo button is mint green, sits in the lower-right part of the screen, and is wider than it is tall. Here’s how those details become a rule.

```python
from screen_state_starter import Region, Rule, detect, load_image

button = Rule(
    "Save changes",
    rgb=(99, 219, 176),
    region=Region(left=0.37, top=0.54, right=0.94, bottom=0.86),
    tolerance=12,
    min_width=0.14,
    min_aspect=2.4,
)
image = load_image("src/screen_state_starter/demo_data/screenshot.png")

for hit in detect(image, [button]).detections:
    print(hit.label, hit.box.center)
```

Try a screenshot of your own and change the target color, search region, and shape limits. Use `load_image()` for PNG and JPEG files, or pass a `uint8` RGB NumPy frame with shape `(height, width, 3)` directly to `detect()`. Save rules as JSON to reuse them from Python and the CLI. [Copyable Python example](examples/detect_button.py) · [Rule format](docs/rule-format.md)

## What you can build

| Project | How Screen State Starter fits |
| --- | --- |
| A macro that waits for a screen change | Watch a region and use a match appearing or disappearing as a trigger in your own code. The example shows how to map a match back to desktop coordinates. [Live capture guide](docs/live-capture.md) |
| A UI regression check | Run the same rules on screenshots from different runs and compare labels and bounds to expected results. [Screenshot tests](tests/test_detection.py) |
| A detector for your own UI | Reuse the color and region helpers for shapes beyond the built-in rectangle and border detectors. The panel example shows how to combine detections into a screen state. [Custom detector guide](docs/write-a-detector.md) |

## See what each rule rejects

Run both sample screenshots with the same rules and save the annotated results.

```text
screen-state demo --debug --annotate demo-result.png
screen-state demo --lookalike --debug --annotate lookalike-result.png
```

Open the lookalike result beside the original. The small mint square fails the button’s minimum-width check. The wide blue stripe fails the rail’s thickness check. These are the same diagnostics you can use when a rule misses an element or matches something it shouldn’t.

Once you have a rule file, run it against any screenshot from the CLI.

```text
screen-state scan screenshot.png --rules rules.json --debug --json matches.json
```

To tune a rule, compare a screenshot where your element is present with one where it should be rejected. Check the search region, then the color, then the shape limits. [Detector tuning walkthrough](docs/tune-a-rule.md)

## Help and contributing

For a detection issue, include a shareable screenshot, the rule you used, and the bounds or rejection you expected. For a detector change, include a screenshot it should match and a lookalike it should reject.

```text
python -m pip install -e ".[dev]"
python -m pytest
python -m ruff check src tests scripts examples
```

## License

Released under the [MIT license](LICENSE)

## Credit

Made by [Noraara](https://github.com/Noraara).
