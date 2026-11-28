# Status panel

This original settings screen contains a mint **Save changes** button and a blue **Settings rail**. The lookalike uses the same colors for a small square and a wider stripe. The demo rules should reject both.

![Expected detections](preview.png)

Run from the repository root after installing the package:

```text
screen-state demo --annotate result.png
screen-state demo --lookalike --debug
```

Compare the first command's output with [expected.json](expected.json). In the second, the rectangle rule rejects a candidate that is too narrow and the border rule rejects a candidate that is too thick.

The framework and CLI use the same [positive screenshot](../../src/screen_state_starter/demo_data/screenshot.png), [lookalike](../../src/screen_state_starter/demo_data/lookalike.png), and [rules](../../src/screen_state_starter/demo_data/rules.json). Run [detect_button.py](../detect_button.py) to see the button's center, or follow the [tuning walkthrough](../../docs/tune-a-rule.md) to adjust the rules and compare both screenshots.
