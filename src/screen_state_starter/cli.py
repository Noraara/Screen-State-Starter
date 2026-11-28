"""Screenshot analysis and the bundled demo from a terminal."""

import argparse
import json
from pathlib import Path

import cv2

from .demo import load_demo
from .detection import detect
from .images import load_image, write_annotation
from .output import write_bytes
from .rules import load_rules


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="screen-state", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    scan = commands.add_parser("scan", help="Analyze a screenshot with your own rules.")
    scan.add_argument("screenshot", type=Path)
    scan.add_argument("--rules", type=Path, required=True)
    demo = commands.add_parser("demo", help="Run the bundled example.")
    demo.add_argument("--lookalike", action="store_true", help="Use the negative example.")
    for command in (scan, demo):
        command.add_argument("--debug", action="store_true", help="Include search regions and rejection reasons.")
        command.add_argument("--json", type=Path, metavar="PATH", help="Write JSON to a file instead of stdout.")
        command.add_argument("--annotate", type=Path, metavar="PNG", help="Save an annotated PNG.")
    args = parser.parse_args(argv)
    try:
        outputs = [path.resolve() for path in (args.json, args.annotate) if path is not None]
        if len(set(outputs)) != len(outputs):
            raise ValueError("Use different paths for the JSON and PNG outputs.")
        if args.annotate and args.annotate.suffix.lower() != ".png":
            raise ValueError("The annotation path must end in .png.")
        if args.command == "demo":
            image, rules = load_demo(lookalike=args.lookalike)
        else:
            if {args.screenshot.resolve(), args.rules.resolve()}.intersection(outputs):
                raise ValueError("Output paths must differ from the screenshot and rules paths.")
            image, rules = load_image(args.screenshot), load_rules(args.rules)
        result = detect(image, rules, debug=args.debug)
        serialized = json.dumps(result.to_dict(), indent=2) + "\n"
        if args.annotate:
            write_annotation(args.annotate, image, result)
        if args.json:
            write_bytes(args.json, serialized.encode("utf-8"))
        else:
            print(serialized, end="")
    except (ValueError, OSError, cv2.error) as exc:
        parser.exit(1, f"screen-state: {exc}\n")
    return 0
