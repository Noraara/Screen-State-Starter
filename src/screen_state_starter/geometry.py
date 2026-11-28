"""Coordinates shared by detectors, capture integrations, and exports."""

from dataclasses import dataclass
from math import ceil, floor, isfinite


@dataclass(frozen=True)
class Box:
    """A full-image pixel box with exclusive right and bottom edges."""

    x: int
    y: int
    width: int
    height: int

    @property
    def center(self) -> tuple[int, int]:
        """Return an integer pixel inside the center of the box."""
        return self.x + self.width // 2, self.y + self.height // 2

    def translated(self, dx: int, dy: int) -> "Box":
        """Move the box to a coordinate space with the given offset."""
        return Box(self.x + dx, self.y + dy, self.width, self.height)


@dataclass(frozen=True)
class Region:
    """An image-relative search region, with each edge between 0 and 1."""

    left: float = 0.0
    top: float = 0.0
    right: float = 1.0
    bottom: float = 1.0

    def __post_init__(self):
        edges = (self.left, self.top, self.right, self.bottom)
        if any(type(edge) not in (int, float) or not 0 <= edge <= 1 for edge in edges):
            raise ValueError("Region edges must be numbers between 0 and 1.")
        if self.left >= self.right or self.top >= self.bottom:
            raise ValueError("Region needs a positive width and height.")

    def pixels(self, width: int, height: int) -> Box:
        if width < 1 or height < 1:
            raise ValueError("Image dimensions must be positive.")
        # Snap floating-point noise at integer boundaries so a drawn region round-trips.
        x = min(width - 1, floor(round(self.left * width, 9)))
        y = min(height - 1, floor(round(self.top * height, 9)))
        right = max(x + 1, ceil(round(self.right * width, 9)))
        bottom = max(y + 1, ceil(round(self.bottom * height, 9)))
        return Box(x, y, right - x, bottom - y)


def finite_number(value: object, name: str, low: float, high: float) -> float:
    if type(value) not in (int, float) or not low <= value <= high or not isfinite(value):
        raise ValueError(f"{name} must be a number between {low:g} and {high:g}.")
    return float(value)
