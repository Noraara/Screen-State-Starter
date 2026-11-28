"""Detect regions using color and geometry in an RGB screenshot."""

from collections.abc import Iterable
from dataclasses import asdict, dataclass
from heapq import heappush, heapreplace

import cv2
import numpy as np
from numpy.typing import NDArray

from .geometry import Box
from .rules import Rule, check_rules

MAX_REJECTED = 40
RgbImage = NDArray[np.uint8]


@dataclass(frozen=True)
class Detection:
    label: str
    box: Box


@dataclass(frozen=True)
class Rejection:
    box: Box
    reason: str


@dataclass(frozen=True)
class RuleReport:
    label: str
    region: Box
    matched_pixels: int
    rejected_count: int
    rejections: tuple[Rejection, ...]


@dataclass(frozen=True)
class Result:
    width: int
    height: int
    detections: tuple[Detection, ...]
    diagnostics: tuple[RuleReport, ...] = ()

    def to_dict(self) -> dict:
        data = {
            "image": {"width": self.width, "height": self.height},
            "detections": [asdict(hit) for hit in self.detections],
        }
        if self.diagnostics:
            data["diagnostics"] = [
                dict(asdict(report), rejections=[asdict(item) for item in report.rejections])
                for report in self.diagnostics
            ]
        return data


def color_mask(image: RgbImage, rule: Rule) -> NDArray[np.uint8]:
    """Return an 8-bit mask using the rule's independent RGB channel tolerance."""
    lower = tuple(max(0, channel - rule.tolerance) for channel in rule.rgb)
    upper = tuple(min(255, channel + rule.tolerance) for channel in rule.rgb)
    return cv2.inRange(image, lower, upper)


def detect(image: RgbImage, rules: Iterable[Rule], *, debug: bool = False) -> Result:
    """Return deterministic results for a non-empty H×W×3 RGB uint8 array."""
    if not isinstance(image, np.ndarray) or image.dtype != np.uint8 or (
        image.ndim != 3 or image.shape[2] != 3 or image.size == 0
    ):
        raise ValueError("Expected a non-empty RGB image (H×W×3, uint8).")
    rules = tuple(rules)
    check_rules(rules)
    height, width = image.shape[:2]
    detections = []
    diagnostics = []
    for rule in rules:
        region = rule.region.pixels(width, height)
        image_crop = image[region.y:region.y + region.height, region.x:region.x + region.width]
        mask = color_mask(image_crop, rule)
        _, _, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
        accepted = []
        largest = []
        rejected_count = 0
        for raw in stats[1:]:
            x, y, w, h, area = map(int, raw)
            reason = _reject(rule, w, h, area, width, height)
            if reason is None:
                accepted.append(Detection(rule.label, Box(region.x + x, region.y + y, w, h)))
            elif debug:
                rejected_count += 1
                candidate = (area, -rejected_count, x, y, w, h, reason)
                if len(largest) < MAX_REJECTED:
                    heappush(largest, candidate)
                elif candidate > largest[0]:
                    heapreplace(largest, candidate)
        detections.extend(sorted(accepted, key=lambda hit: (hit.box.y, hit.box.x)))
        if debug:
            diagnostics.append(RuleReport(
                rule.label, region, int(stats[1:, 4].sum()), rejected_count,
                tuple(Rejection(Box(region.x + x, region.y + y, w, h), reason)
                      for _, _, x, y, w, h, reason in sorted(largest, reverse=True)),
            ))
    return Result(width, height, tuple(detections), tuple(diagnostics))


def _reject(rule: Rule, w: int, h: int, area: int, width: int, height: int) -> str | None:
    fill = area / (w * h)
    if rule.kind == "border":
        thickness, span = (w / width, h / height) if rule.orientation == "vertical" else (h / height, w / width)
        if thickness > rule.max_thickness:
            return f"Thickness {thickness:.1%} exceeds {rule.max_thickness:.1%}."
        if span < rule.min_span:
            return f"Span {span:.1%} is below {rule.min_span:.1%}."
        if fill < rule.min_coverage:
            return f"Coverage {fill:.1%} is below {rule.min_coverage:.1%}."
        return None
    if w / width < rule.min_width:
        return f"Width {w / width:.1%} is below {rule.min_width:.1%}."
    if h / height < rule.min_height:
        return f"Height {h / height:.1%} is below {rule.min_height:.1%}."
    if w / h < rule.min_aspect:
        return f"Aspect ratio {w / h:.2f} is below {rule.min_aspect:g}."
    if fill < rule.min_fill:
        return f"Fill {fill:.1%} is below {rule.min_fill:.1%}."
    return None
