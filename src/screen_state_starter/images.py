"""Decode screenshots and draw portable PNG annotations."""

from pathlib import Path

import cv2
import numpy as np

from .detection import Result, RgbImage
from .geometry import Box
from .output import write_bytes

MATCH = (87, 244, 185)
REJECTED = (255, 164, 104)
REGION = (122, 183, 255)
MAX_PIXELS = 24_000_000


def decode_image(data: bytes) -> RgbImage:
    if not data.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff")):
        raise ValueError("Choose a PNG or JPEG screenshot.")
    try:
        image = cv2.imdecode(np.frombuffer(data, dtype=np.uint8), cv2.IMREAD_UNCHANGED)
    except cv2.error as exc:
        raise ValueError("Could not decode the screenshot.") from exc
    if image is None:
        raise ValueError("Could not decode the screenshot.")
    if image.shape[0] * image.shape[1] > MAX_PIXELS:
        raise ValueError("Screenshot exceeds 24 megapixels. Resize it and try again.")
    if image.dtype == np.uint16:
        image = cv2.convertScaleAbs(image, alpha=1 / 257)
    if image.ndim == 2:
        return cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
    if image.shape[2] == 4:
        # Composite transparent screenshots over white to give invisible pixels consistent RGB values.
        alpha = image[..., 3:4].astype(np.uint16)
        bgr = ((image[..., :3] * alpha + 255 * (255 - alpha) + 127) // 255).astype(np.uint8)
        return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)


def load_image(path: str | Path) -> RgbImage:
    path = Path(path)
    try:
        return decode_image(path.read_bytes())
    except (OSError, ValueError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def png_bytes(image: RgbImage) -> bytes:
    okay, encoded = cv2.imencode(".png", cv2.cvtColor(image, cv2.COLOR_RGB2BGR))
    if not okay:
        raise ValueError("Could not encode the PNG.")
    return encoded.tobytes()


def write_annotation(path: str | Path, image: RgbImage, result: Result) -> None:
    overlay = image.copy()
    for report in result.diagnostics:
        _draw_box(overlay, report.region, REGION, 1)
        for candidate in report.rejections:
            _draw_box(overlay, candidate.box, REJECTED, 1)
    for hit in result.detections:
        _draw_box(overlay, hit.box, MATCH, 2)
        label = hit.label.encode("ascii", "replace").decode()
        baseline = max(12, hit.box.y - 5)
        origin = (hit.box.x + 1, baseline)
        cv2.putText(overlay, label, origin, cv2.FONT_HERSHEY_SIMPLEX, 0.44, (12, 22, 36), 3, cv2.LINE_AA)
        cv2.putText(overlay, label, origin, cv2.FONT_HERSHEY_SIMPLEX, 0.44, MATCH, 1, cv2.LINE_AA)
    write_bytes(path, png_bytes(overlay))


def _draw_box(canvas: RgbImage, box: Box, color: tuple[int, int, int], thickness: int) -> None:
    cv2.rectangle(canvas, (box.x, box.y),
                  (box.x + box.width - 1, box.y + box.height - 1), color, thickness)
