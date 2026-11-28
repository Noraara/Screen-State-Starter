"""Find the Save changes button in the bundled example or your own screenshot."""

import argparse
from pathlib import Path

from screen_state_starter import Region, Rule, detect, load_image

DEMO = Path(__file__).resolve().parents[1] / "src/screen_state_starter/demo_data/screenshot.png"
BUTTON = Rule(
    "Save changes",
    rgb=(99, 219, 176),
    region=Region(left=0.37, top=0.54, right=0.94, bottom=0.86),
    tolerance=12,
    min_width=0.14,
    min_aspect=2.4,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("screenshot", nargs="?", type=Path, default=DEMO)
    args = parser.parse_args()
    try:
        result = detect(load_image(args.screenshot), [BUTTON], debug=True)
    except ValueError as exc:
        parser.exit(1, f"{exc}\n")
    for hit in result.detections:
        print(f"{hit.label}: {hit.box}, center={hit.box.center}")
    if result.detections:
        return
    report = result.diagnostics[0]
    print(f"{BUTTON.label} not found. {report.matched_pixels:,} pixels matched the target color.")
    for candidate in report.rejections[:3]:
        print(f"  {candidate.reason} {candidate.box}")


if __name__ == "__main__":
    main()
