"""Report UI elements appearing or disappearing in a chosen desktop region."""

import argparse
from math import isfinite
from time import sleep

import numpy as np

from screen_state_starter import detect, load_rules


def watch(capture, region, rules, *, interval=0.2, frame_limit=None):
    """Reuse one capture session and report changes in each rule's presence."""
    previous = {}
    frame_count = 0
    while frame_limit is None or frame_count < frame_limit:
        shot = capture.grab(region)
        frame = np.frombuffer(shot.rgb, dtype=np.uint8).reshape(shot.height, shot.width, 3)
        visible = {}
        for hit in detect(frame, rules).detections:
            visible.setdefault(hit.label, hit.box.translated(shot.left, shot.top))

        for rule in rules:
            box = visible.get(rule.label)
            present = box is not None
            if present != previous.get(rule.label):
                message = f"present at desktop center {box.center}" if box else "absent"
                print(f"{rule.label}: {message}", flush=True)
            previous[rule.label] = present
        frame_count += 1
        if frame_limit is None or frame_count < frame_limit:
            sleep(interval)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rules", help="Path to a JSON rule set")
    parser.add_argument("--region", required=True, nargs=4, type=int, metavar=("LEFT", "TOP", "WIDTH", "HEIGHT"))
    parser.add_argument("--interval", type=float, default=0.2, help="Seconds between frames (default 0.2)")
    parser.add_argument("--frames", type=int, help="Stop after this many frames. Defaults to watching until Ctrl+C.")
    args = parser.parse_args()
    left, top, width, height = args.region
    if width < 1 or height < 1:
        parser.error("Region width and height must be positive.")
    if not isfinite(args.interval) or args.interval <= 0:
        parser.error("Interval must be a positive number.")
    if args.frames is not None and args.frames < 1:
        parser.error("Frame count must be positive.")
    try:
        from mss import MSS, ScreenShotError
    except ImportError:
        parser.exit(1, 'Install live capture support with python -m pip install ".[capture]".\n')
    try:
        rules = load_rules(args.rules)
        if not rules:
            raise ValueError("The rule set needs at least one rule.")
        with MSS() as capture:
            watch(capture, (left, top, left + width, top + height), rules,
                  interval=args.interval, frame_limit=args.frames)
    except KeyboardInterrupt:
        return
    except (ValueError, OSError, ScreenShotError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
