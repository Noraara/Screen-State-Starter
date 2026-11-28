"""Draw the original settings screen and its same-color lookalike."""

from pathlib import Path

import cv2
import numpy as np

from screen_state_starter.images import png_bytes

DESTINATION = Path(__file__).resolve().parents[1] / "src" / "screen_state_starter" / "demo_data"
BG, PANEL, SIDE, STROKE = (12, 21, 35), (23, 38, 58), (17, 28, 45), (42, 62, 85)
MINT, BLUE, INK, MUTED = (99, 219, 176), (79, 143, 239), (233, 243, 252), (166, 185, 205)


def screenshot(lookalike: bool) -> np.ndarray:
    image = np.full((540, 900, 3), BG, dtype=np.uint8)

    def rectangle(x, y, width, height, color, radius=0):
        if not radius:
            image[y:y + height, x:x + width] = color
            return
        cv2.rectangle(image, (x + radius, y), (x + width - radius - 1, y + height - 1), color, -1)
        cv2.rectangle(image, (x, y + radius), (x + width - 1, y + height - radius - 1), color, -1)
        for cx in (x + radius, x + width - radius - 1):
            for cy in (y + radius, y + height - radius - 1):
                cv2.circle(image, (cx, cy), radius, color, -1, cv2.LINE_AA)

    def text(value, x, y, *, scale=0.52, color=INK, bold=False):
        cv2.putText(image, value, (x, y), cv2.FONT_HERSHEY_SIMPLEX, scale,
                    color, 2 if bold else 1, cv2.LINE_AA)

    rectangle(22, 20, 856, 500, STROKE, 17)
    rectangle(23, 21, 854, 498, SIDE, 16)
    rectangle(43, 40, 27, 27, BLUE, 7)
    cv2.line(image, (51, 54), (62, 54), INK, 2, cv2.LINE_AA)
    cv2.line(image, (56, 49), (56, 59), INK, 2, cv2.LINE_AA)
    text("Northstar", 80, 60, scale=0.65, bold=True)
    text("Workspace settings", 682, 60, color=MUTED)
    rectangle(42, 82, 816, 1, STROKE)
    text("WORKSPACE", 52, 124, color=MUTED, scale=0.4)
    rectangle(44, 140, 215, 37, (35, 57, 82), 7)
    text("Preferences", 58, 164, bold=True)
    text("Notifications", 58, 211, color=MUTED)
    text("Accessibility", 58, 252, color=MUTED)
    text("About", 58, 293, color=MUTED)
    rectangle(305, 101, 543, 365, PANEL, 13)
    rectangle(324, 127, 41 if lookalike else 6, 176, BLUE)
    text("Preferences", 389, 148, scale=0.82, bold=True)
    text("Choose how the workspace opens.", 389, 178, color=MUTED)
    rectangle(387, 198, 415, 1, STROKE)
    text("Startup view", 389, 229, bold=True)
    text("Show the project overview on launch", 389, 252, color=MUTED, scale=0.46)
    rectangle(753, 217, 48, 24, (34, 80, 84), 11)
    cv2.circle(image, (788, 229), 7, MINT, -1, cv2.LINE_AA)
    rectangle(387, 274, 415, 1, STROKE)
    text("Status", 389, 311, bold=True)
    text("All changes are local to this workspace.", 389, 335, color=MUTED, scale=0.46)
    rectangle(394, 390, 42, 11, MINT, 4)
    if lookalike:
        rectangle(633, 369, 49, 49, MINT, 10)
        text("Draft", 703, 398, color=MUTED)
    else:
        rectangle(629, 367, 171, 49, MINT, 9)
        cv2.putText(image, "Save changes", (648, 397), cv2.FONT_HERSHEY_SIMPLEX, 0.57, BG, 2, cv2.LINE_8)
    text("Settings are saved on this device", 50, 490, color=MUTED, scale=0.45)
    return image


if __name__ == "__main__":
    for name, is_lookalike in (("screenshot.png", False), ("lookalike.png", True)):
        DESTINATION.joinpath(name).write_bytes(png_bytes(screenshot(is_lookalike)))
