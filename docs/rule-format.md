# Rule format

A rule file is JSON with `"version": 1` and a `"rules"` array. Each rule has a unique `label` and an `rgb` triplet of integers in the range 0–255. The optional `tolerance` defaults to 16 and sets the same maximum difference for each channel.

| Field | Default | Meaning |
|---|---|---|
| `kind` | `"rectangle"` | `"rectangle"` or `"border"` |
| `region` | Full screenshot | `left`, `top`, `right`, `bottom` edges between 0 and 1 |
| `min_width` | 0.025 | Rectangle width as a fraction of screenshot width |
| `min_height` | 0.025 | Rectangle height as a fraction of screenshot height |
| `min_aspect` | 1.5 | Rectangle width divided by height |
| `min_fill` | 0.68 | Fraction of pixels in the component's box belonging to the component |
| `orientation` | `"vertical"` | Direction of the expected border, `"vertical"` or `"horizontal"` |
| `max_thickness` | 0.025 | Maximum border thickness as a fraction of image width for a vertical border, or image height for a horizontal border |
| `min_span` | 0.1 | Minimum border span as a fraction of the full image along the long axis |
| `min_coverage` | 0.75 | Minimum fraction of pixels in the border's box belonging to the component |

Use fractions in JSON. For example, write `0.12` for 12%.

Each connected component is evaluated inside its search region. If the region cuts through an element, the measured shape is clipped. Outputs use `x`, `y`, `width`, and `height` in full-image pixels with the origin at the upper left. The right edge is `x + width` and the bottom edge is `y + height`, both exclusive.

Debug reports include each search region, matching pixel count, total rejected components, and the failed check for up to 40 of the largest rejected components per rule. A report with zero matching pixels points to color or region settings. A report with matching pixels and rejected components points to shape settings.
