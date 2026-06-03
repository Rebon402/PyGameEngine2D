import math

try:
    import pytweening as _pt
    _PYTWEENING = True
    ease_in_back = _pt.easeInBack
    ease_out_back = _pt.easeOutBack
    ease_in_out_back = _pt.easeInOutBack
    ease_in_expo = _pt.easeInExpo
    ease_out_expo = _pt.easeOutExpo
    ease_in_circ = _pt.easeInCirc
    ease_out_circ = _pt.easeOutCirc
    ease_in_out_circ = _pt.easeInOutCirc
except ImportError:
    _PYTWEENING = False
    ease_in_back = None
    ease_out_back = None
    ease_in_out_back = None
    ease_in_expo = None
    ease_out_expo = None
    ease_in_circ = None
    ease_out_circ = None
    ease_in_out_circ = None

__all__ = [
    "linear",
    "ease_in_quad",
    "ease_out_quad",
    "ease_in_out_quad",
    "ease_in_cubic",
    "ease_out_cubic",
    "ease_in_out_cubic",
    "ease_in_quart",
    "ease_out_quart",
    "ease_in_out_quart",
    "ease_in_sine",
    "ease_out_sine",
    "ease_in_out_sine",
    "ease_out_bounce",
    "ease_in_bounce",
    "ease_out_elastic",
    "ease_in_elastic",
    "ease_in_back",
    "ease_out_back",
    "ease_in_out_back",
    "ease_in_expo",
    "ease_out_expo",
    "ease_in_circ",
    "ease_out_circ",
    "ease_in_out_circ",
    "get_easing",
    "EASING_MAP",
]


def linear(t: float) -> float:
    return t


def ease_in_quad(t: float) -> float:
    return t * t


def ease_out_quad(t: float) -> float:
    return t * (2.0 - t)


def ease_in_out_quad(t: float) -> float:
    if t < 0.5:
        return 2.0 * t * t
    return -1.0 + (4.0 - 2.0 * t) * t


def ease_in_cubic(t: float) -> float:
    return t * t * t


def ease_out_cubic(t: float) -> float:
    t -= 1.0
    return t * t * t + 1.0


def ease_in_out_cubic(t: float) -> float:
    if t < 0.5:
        return 4.0 * t * t * t
    t = 2.0 * t - 2.0
    return 0.5 * t * t * t + 1.0


def ease_in_quart(t: float) -> float:
    return t * t * t * t


def ease_out_quart(t: float) -> float:
    t -= 1.0
    return -(t * t * t * t) + 1.0


def ease_in_out_quart(t: float) -> float:
    if t < 0.5:
        return 8.0 * t * t * t * t
    t = t - 1.0
    return -8.0 * t * t * t * t + 1.0


def ease_in_sine(t: float) -> float:
    return 1.0 - math.cos(t * (math.pi / 2.0))


def ease_out_sine(t: float) -> float:
    return math.sin(t * (math.pi / 2.0))


def ease_in_out_sine(t: float) -> float:
    return -0.5 * (math.cos(math.pi * t) - 1.0)


def ease_out_bounce(t: float) -> float:
    if t < 1.0 / 2.75:
        return 7.5625 * t * t
    elif t < 2.0 / 2.75:
        t -= 1.5 / 2.75
        return 7.5625 * t * t + 0.75
    elif t < 2.5 / 2.75:
        t -= 2.25 / 2.75
        return 7.5625 * t * t + 0.9375
    t -= 2.625 / 2.75
    return 7.5625 * t * t + 0.984375


def ease_in_bounce(t: float) -> float:
    return 1.0 - ease_out_bounce(1.0 - t)


def ease_out_elastic(t: float) -> float:
    if t == 0.0 or t == 1.0:
        return t
    return math.pow(2.0, -10.0 * t) * math.sin((t - 1.0 / 4.0) * (2.0 * math.pi) / 0.3) + 1.0


def ease_in_elastic(t: float) -> float:
    if t == 0.0 or t == 1.0:
        return t
    return -math.pow(2.0, 10.0 * t - 10.0) * math.sin((t - 1.0 / 4.0) * (2.0 * math.pi) / 0.3)


def get_easing(name: str):
    _easings = {
        "linear": linear,
        "ease_in_quad": ease_in_quad,
        "ease_out_quad": ease_out_quad,
        "ease_in_out_quad": ease_in_out_quad,
        "ease_in_cubic": ease_in_cubic,
        "ease_out_cubic": ease_out_cubic,
        "ease_in_out_cubic": ease_in_out_cubic,
        "ease_in_quart": ease_in_quart,
        "ease_out_quart": ease_out_quart,
        "ease_in_out_quart": ease_in_out_quart,
        "ease_in_sine": ease_in_sine,
        "ease_out_sine": ease_out_sine,
        "ease_in_out_sine": ease_in_out_sine,
        "ease_out_bounce": ease_out_bounce,
        "ease_in_bounce": ease_in_bounce,
        "ease_out_elastic": ease_out_elastic,
        "ease_in_elastic": ease_in_elastic,
    }
    if _PYTWEENING:
        _easings.update(
            {
                "ease_in_back": ease_in_back,
                "ease_out_back": ease_out_back,
                "ease_in_out_back": ease_in_out_back,
                "ease_in_expo": ease_in_expo,
                "ease_out_expo": ease_out_expo,
                "ease_in_circ": ease_in_circ,
                "ease_out_circ": ease_out_circ,
                "ease_in_out_circ": ease_in_out_circ,
            }
        )
    return _easings.get(name, linear)


EASING_MAP: dict[str, callable] = {
    "linear": linear,
    "ease_in_quad": ease_in_quad,
    "ease_out_quad": ease_out_quad,
    "ease_in_out_quad": ease_in_out_quad,
    "ease_in_cubic": ease_in_cubic,
    "ease_out_cubic": ease_out_cubic,
    "ease_in_out_cubic": ease_in_out_cubic,
    "ease_in_quart": ease_in_quart,
    "ease_out_quart": ease_out_quart,
    "ease_in_out_quart": ease_in_out_quart,
    "ease_in_sine": ease_in_sine,
    "ease_out_sine": ease_out_sine,
    "ease_in_out_sine": ease_in_out_sine,
    "ease_out_bounce": ease_out_bounce,
    "ease_in_bounce": ease_in_bounce,
    "ease_out_elastic": ease_out_elastic,
    "ease_in_elastic": ease_in_elastic,
}
if _PYTWEENING:
    EASING_MAP.update(
        {
            "ease_in_back": ease_in_back,
            "ease_out_back": ease_out_back,
            "ease_in_out_back": ease_in_out_back,
            "ease_in_expo": ease_in_expo,
            "ease_out_expo": ease_out_expo,
            "ease_in_circ": ease_in_circ,
            "ease_out_circ": ease_out_circ,
            "ease_in_out_circ": ease_in_out_circ,
        }
    )
