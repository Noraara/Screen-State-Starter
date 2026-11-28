"""Public Python API for Screen State Starter."""

from .detection import Detection, Rejection, Result, RuleReport, color_mask, detect
from .geometry import Box, Region
from .images import load_image, write_annotation
from .rules import Rule, load_rules, save_rules

__all__ = [
    "Box", "Detection", "Region", "Rejection", "Result", "Rule", "RuleReport",
    "color_mask", "detect", "load_image", "load_rules", "save_rules", "write_annotation",
]
