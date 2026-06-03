import math

from .vec2 import Vec2

__all__ = ["Mat3"]


class Mat3:
    __slots__ = ("m",)

    def __init__(self, m: list[float] | None = None) -> None:
        if m is None:
            self.m = [1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0]
        else:
            self.m = m[:]

    @staticmethod
    def identity() -> "Mat3":
        return Mat3()

    @staticmethod
    def translation(x: float, y: float) -> "Mat3":
        return Mat3([1.0, 0.0, 0.0, 0.0, 1.0, 0.0, x, y, 1.0])

    @staticmethod
    def rotation(angle_rad: float) -> "Mat3":
        c = math.cos(angle_rad)
        s = math.sin(angle_rad)
        return Mat3([c, s, 0.0, -s, c, 0.0, 0.0, 0.0, 1.0])

    @staticmethod
    def scaling(sx: float, sy: float) -> "Mat3":
        return Mat3([sx, 0.0, 0.0, 0.0, sy, 0.0, 0.0, 0.0, 1.0])

    def __mul__(self, other: "Mat3") -> "Mat3":
        a = self.m
        b = other.m
        return Mat3(
            [
                a[0] * b[0] + a[1] * b[3] + a[2] * b[6],
                a[0] * b[1] + a[1] * b[4] + a[2] * b[7],
                a[0] * b[2] + a[1] * b[5] + a[2] * b[8],
                a[3] * b[0] + a[4] * b[3] + a[5] * b[6],
                a[3] * b[1] + a[4] * b[4] + a[5] * b[7],
                a[3] * b[2] + a[4] * b[5] + a[5] * b[8],
                a[6] * b[0] + a[7] * b[3] + a[8] * b[6],
                a[6] * b[1] + a[7] * b[4] + a[8] * b[7],
                a[6] * b[2] + a[7] * b[5] + a[8] * b[8],
            ]
        )

    def transform_point(self, v: Vec2) -> Vec2:
        m = self.m
        x = v.x * m[0] + v.y * m[3] + m[6]
        y = v.x * m[1] + v.y * m[4] + m[7]
        return Vec2(x, y)

    def transform_vec(self, v: Vec2) -> Vec2:
        m = self.m
        x = v.x * m[0] + v.y * m[3]
        y = v.x * m[1] + v.y * m[4]
        return Vec2(x, y)

    def determinant(self) -> float:
        a = self.m
        return (
            a[0] * (a[4] * a[8] - a[5] * a[7])
            - a[1] * (a[3] * a[8] - a[5] * a[6])
            + a[2] * (a[3] * a[7] - a[4] * a[6])
        )

    def inverse(self) -> "Mat3":
        a = self.m
        det = self.determinant()
        if abs(det) < 1e-12:
            return Mat3()
        inv_det = 1.0 / det
        return Mat3(
            [
                (a[4] * a[8] - a[5] * a[7]) * inv_det,
                (a[2] * a[7] - a[1] * a[8]) * inv_det,
                (a[1] * a[5] - a[2] * a[4]) * inv_det,
                (a[5] * a[6] - a[3] * a[8]) * inv_det,
                (a[0] * a[8] - a[2] * a[6]) * inv_det,
                (a[2] * a[3] - a[0] * a[5]) * inv_det,
                (a[3] * a[7] - a[4] * a[6]) * inv_det,
                (a[1] * a[6] - a[0] * a[7]) * inv_det,
                (a[0] * a[4] - a[1] * a[3]) * inv_det,
            ]
        )
