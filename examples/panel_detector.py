"""Example Python-only detector for broad panels with small horizontal gaps."""

import argparse

import numpy as np

from screen_state_starter import Box, Region, Rule, color_mask, load_image


def find_panels(image, rgb, region=Region()):
    """Find colored row bands that cover much of this region."""
    height, width = image.shape[:2]
    crop = region.pixels(width, height)
    view = image[crop.y:crop.y + crop.height, crop.x:crop.x + crop.width]
    mask = color_mask(view, Rule("Panel", rgb, tolerance=6)) != 0
    rows = mask.mean(axis=1) >= 0.40
    edges = np.flatnonzero(np.diff(np.r_[False, rows, False]))
    groups = []
    gap = max(1, round(height * 0.018))
    for top, bottom in zip(edges[::2], edges[1::2]):
        top, bottom = int(top), int(bottom)
        if groups and top - groups[-1][1] <= gap:
            groups[-1] = (groups[-1][0], bottom)
        else:
            groups.append((top, bottom))
    panels = []
    for top, bottom in groups:
        if bottom - top < height * 0.08:
            continue
        columns = np.flatnonzero(mask[top:bottom].mean(axis=0) >= 0.25)
        if columns.size:
            left, right = int(columns[0]), int(columns[-1]) + 1
            panels.append(Box(crop.x + left, crop.y + top, right - left, bottom - top))
    return panels


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("screenshot")
    parser.add_argument("rgb", type=int, nargs=3)
    args = parser.parse_args()
    print(find_panels(load_image(args.screenshot), tuple(args.rgb), Region(0.32, 0.17, 0.97, 0.88)))
