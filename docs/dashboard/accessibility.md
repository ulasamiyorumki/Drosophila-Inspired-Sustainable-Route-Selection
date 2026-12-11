# Accessibility check

The UI uses text and route IDs in addition to color, has visible keyboard focus, and disables motion where the user requests reduced motion. It does not use map tiles. Route paths also use different dash patterns. Tables remain horizontally scrollable on small screens.

WCAG contrast ratios calculated from the implemented CSS sRGB colors:

| Text / foreground | Background | Contrast |
|---|---|---:|
| `#eef1ff` | `#080b17` | 17.43:1 |
| `#b6bbce` | `#12182a` | 9.24:1 |
| `#e1d7ff` | `#241d3d` | 11.66:1 |
| `#eef1ff` | `#171c31` | 14.97:1 |

Ratios are computed using the WCAG relative luminance formula; normal text meets the 4.5:1 AA threshold in these combinations. Run a visual review at browser zoom and on a narrow viewport before presenting the app.
