import colorsys
import random

__all__ = [
    "lerp_color",
    "hex_to_rgb",
    "rgb_to_hex",
    "hsv_to_rgb",
    "rgb_to_hsv",
    "brighten",
    "darken",
    "with_alpha",
    "random_color",
]


def lerp_color(a: tuple, b: tuple, t: float) -> tuple:
    r = a[0] + (b[0] - a[0]) * t
    g = a[1] + (b[1] - a[1]) * t
    bl = a[2] + (b[2] - a[2]) * t
    al = a[3] + (b[3] - a[3]) * t if len(a) > 3 and len(b) > 3 else a[3] if len(a) > 3 else 255
    return (int(r), int(g), int(bl), int(al))


def hex_to_rgb(hex_str: str) -> tuple:
    hex_str = hex_str.lstrip("#")
    if len(hex_str) != 6:
        return (0, 0, 0)
    r = int(hex_str[0:2], 16)
    g = int(hex_str[2:4], 16)
    b = int(hex_str[4:6], 16)
    return (r, g, b)


def rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{r:02X}{g:02X}{b:02X}"


def hsv_to_rgb(h: float, s: float, v: float) -> tuple:
    r, g, b = colorsys.hsv_to_rgb(h / 360.0, s, v)
    return (int(r * 255), int(g * 255), int(b * 255))


def rgb_to_hsv(r: int, g: int, b: int) -> tuple:
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    return (h * 360.0, s, v)


def brighten(color: tuple, amount: float) -> tuple:
    r = min(int(color[0] + 255.0 * amount), 255)
    g = min(int(color[1] + 255.0 * amount), 255)
    b = min(int(color[2] + 255.0 * amount), 255)
    return (r, g, b)


def darken(color: tuple, amount: float) -> tuple:
    r = max(int(color[0] - 255.0 * amount), 0)
    g = max(int(color[1] - 255.0 * amount), 0)
    b = max(int(color[2] - 255.0 * amount), 0)
    return (r, g, b)


def with_alpha(color: tuple, alpha: int) -> tuple:
    if len(color) == 4:
        return (color[0], color[1], color[2], alpha)
    return (color[0], color[1], color[2], alpha)


def random_color(seed: int = None) -> tuple:
    if seed is not None:
        rng = random.Random(seed)
        return (rng.randint(0, 255), rng.randint(0, 255), rng.randint(0, 255))
    return (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
