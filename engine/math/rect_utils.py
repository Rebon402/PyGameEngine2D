import math

import pygame

from .vec2 import Vec2

__all__ = [
    "clamp",
    "lerp",
    "smoothstep",
    "sign",
    "approach",
    "remap",
    "almost_equal",
    "wrap_angle",
    "frect_overlap",
    "frect_contains_point",
]


def clamp(v: float, lo: float, hi: float) -> float:
    if v < lo:
        return lo
    if v > hi:
        return hi
    return v


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    t = clamp((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def sign(x: float) -> float:
    if x > 0.0:
        return 1.0
    if x < 0.0:
        return -1.0
    return 0.0


def approach(current: float, target: float, step: float) -> float:
    if current < target:
        return min(current + step, target)
    return max(current - step, target)


def remap(value: float, in_min: float, in_max: float, out_min: float, out_max: float) -> float:
    t = (value - in_min) / (in_max - in_min)
    return out_min + (out_max - out_min) * t


def almost_equal(a: float, b: float, eps: float = 1e-6) -> bool:
    return abs(a - b) < eps


def wrap_angle(angle_rad: float) -> float:
    pi = math.pi
    while angle_rad <= -pi:
        angle_rad += 2.0 * pi
    while angle_rad > pi:
        angle_rad -= 2.0 * pi
    return angle_rad


def frect_overlap(a: pygame.FRect, b: pygame.FRect) -> bool:
    return a.colliderect(b)


def frect_contains_point(rect: pygame.FRect, point: Vec2) -> bool:
    px = point.x
    py = point.y
    return px >= rect.x and px < rect.x + rect.w and py >= rect.y and py < rect.y + rect.h
