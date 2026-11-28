# Use live frames

The [screen watcher](../examples/watch_region.py) takes a desktop rectangle and reports when a rule first matches, stops matching, or matches again. It reuses one capture session. Install the optional capture dependency from the repository root:

```text
python -m pip install ".[capture]"
```

Use a rule file for the UI on your screen. For example, to watch a 900 × 540 rectangle whose upper-left pixel is at desktop coordinate (100, 100):

```text
python examples/watch_region.py rules.json --region 100 100 900 540
```

Press Ctrl+C to stop, or add `--frames 15` for a short run. Choose a rectangle completely inside a display. Keep your target visible and use the same framing for tuning that you use for live capture. Screens naturally report no matches until they contain an element described by your rules.

### Map a detection back to the desktop

Detections are relative to the captured frame. Add the captured frame's desktop origin before passing a point to other code:

```python
from screen_state_starter import Box

match = Box(x=40, y=16, width=28, height=10)
desktop_box = match.translated(dx=100, dy=100)
assert desktop_box.center == (154, 121)
```

An origin can be negative on a display to the left of or above the primary display. If another API uses logical coordinates, convert the desktop pixel coordinates to that API's units at the integration boundary. The watcher prints positions in the capture backend's desktop pixel coordinates.

Use the example's presence transitions to trigger your own callbacks. If an element flickers during animation, require several consecutive observations before treating it as a state change.
