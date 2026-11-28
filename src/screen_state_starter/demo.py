"""Load the same examples in installed copies and source checkouts."""

from importlib.resources import files

from .images import decode_image
from .rules import parse_rules


def load_demo(*, lookalike: bool = False):
    data = files(__package__).joinpath("demo_data")
    screenshot = "lookalike.png" if lookalike else "screenshot.png"
    return decode_image(data.joinpath(screenshot).read_bytes()), parse_rules(
        data.joinpath("rules.json").read_text(encoding="utf-8")
    )
