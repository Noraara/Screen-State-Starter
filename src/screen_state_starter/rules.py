"""Validate and round-trip the rule format used by all entry points."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from .geometry import Region, finite_number
from .output import write_bytes

VERSION = 1
KINDS = ("rectangle", "border")


@dataclass(frozen=True)
class Rule:
    label: str
    rgb: tuple[int, int, int]
    kind: str = "rectangle"
    region: Region = Region()
    tolerance: int = 16
    min_width: float = 0.025
    min_height: float = 0.025
    min_aspect: float = 1.5
    min_fill: float = 0.68
    orientation: str = "vertical"
    max_thickness: float = 0.025
    min_span: float = 0.1
    min_coverage: float = 0.75

    def __post_init__(self):
        if not isinstance(self.label, str) or not self.label.strip() or len(self.label) > 80:
            raise ValueError("Label must contain 1 to 80 characters.")
        if any(not char.isprintable() for char in self.label):
            raise ValueError("Label must fit on one line and contain printable characters.")
        if self.kind not in KINDS:
            raise ValueError("Detector must be rectangle or border.")
        if not isinstance(self.region, Region):
            raise ValueError("Region must be a Region.")
        if type(self.rgb) not in (tuple, list) or len(self.rgb) != 3 or any(
            type(channel) is not int or not 0 <= channel <= 255 for channel in self.rgb
        ):
            raise ValueError("Color must contain three RGB integers between 0 and 255.")
        object.__setattr__(self, "rgb", tuple(self.rgb))
        if type(self.tolerance) is not int or not 0 <= self.tolerance <= 255:
            raise ValueError("Tolerance must be an integer between 0 and 255.")
        for name in ("min_width", "min_height", "min_fill", "max_thickness", "min_span", "min_coverage"):
            finite_number(getattr(self, name), name, 0.000001, 1)
        finite_number(self.min_aspect, "min_aspect", 0.001, 1000)
        if self.orientation not in ("vertical", "horizontal"):
            raise ValueError("Orientation must be vertical or horizontal.")

    @classmethod
    def from_dict(cls, item: dict) -> "Rule":
        if not isinstance(item, dict):
            raise ValueError("Each rule must be an object.")
        fields = dict(item)
        try:
            fields["region"] = Region(**fields.get("region", {}))
            return cls(**fields)
        except TypeError as exc:
            raise ValueError(f"Invalid rule fields. {exc}") from exc


def check_rules(rules: tuple[Rule, ...]) -> None:
    labels = set()
    for rule in rules:
        if not isinstance(rule, Rule):
            raise ValueError("Expected Rule objects.")
        key = rule.label.strip().casefold()
        if key in labels:
            raise ValueError(f"Duplicate rule label: {rule.label}")
        labels.add(key)


def parse_rules(text: str) -> tuple[Rule, ...]:
    document = json.loads(text)
    if not isinstance(document, dict) or set(document) != {"version", "rules"}:
        raise ValueError("Rule file must contain version and rules.")
    if type(document["version"]) is not int or document["version"] != VERSION:
        raise ValueError(f"Rule file version must be {VERSION}.")
    if not isinstance(document["rules"], list):
        raise ValueError("Rules must be a list.")
    rules = tuple(Rule.from_dict(item) for item in document["rules"])
    check_rules(rules)
    return rules


def load_rules(path: str | Path) -> tuple[Rule, ...]:
    path = Path(path)
    try:
        return parse_rules(path.read_text(encoding="utf-8-sig"))
    except (ValueError, OSError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def save_rules(path: str | Path, rules: tuple[Rule, ...]) -> None:
    check_rules(rules)
    document = {"version": VERSION, "rules": [asdict(rule) for rule in rules]}
    write_bytes(path, (json.dumps(document, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
