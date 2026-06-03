import math

__all__ = ["Vec2"]


class Vec2:
    __slots__ = ("x", "y")

    def __init__(self, x: float = 0.0, y: float = 0.0) -> None:
        self.x = x
        self.y = y

    def __add__(self, other: "Vec2") -> "Vec2":
        return Vec2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: "Vec2") -> "Vec2":
        return Vec2(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar: float) -> "Vec2":
        return Vec2(self.x * scalar, self.y * scalar)

    def __truediv__(self, scalar: float) -> "Vec2":
        return Vec2(self.x / scalar, self.y / scalar)

    def __neg__(self) -> "Vec2":
        return Vec2(-self.x, -self.y)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Vec2):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __repr__(self) -> str:
        return f"Vec2({self.x}, {self.y})"

    def __hash__(self) -> int:
        return hash((self.x, self.y))

    def __rmul__(self, scalar: float) -> "Vec2":
        return Vec2(self.x * scalar, self.y * scalar)

    def __iadd__(self, other: "Vec2") -> "Vec2":
        self.x += other.x
        self.y += other.y
        return self

    def __isub__(self, other: "Vec2") -> "Vec2":
        self.x -= other.x
        self.y -= other.y
        return self

    def __imul__(self, scalar: float) -> "Vec2":
        self.x *= scalar
        self.y *= scalar
        return self

    def __itruediv__(self, scalar: float) -> "Vec2":
        self.x /= scalar
        self.y /= scalar
        return self

    def length(self) -> float:
        return math.hypot(self.x, self.y)

    def length_sq(self) -> float:
        return self.x * self.x + self.y * self.y

    def normalize(self) -> "Vec2":
        len_sq = self.x * self.x + self.y * self.y
        if len_sq == 0.0:
            return Vec2(0.0, 0.0)
        inv_len = 1.0 / math.sqrt(len_sq)
        return Vec2(self.x * inv_len, self.y * inv_len)

    def normalize_ip(self) -> None:
        len_sq = self.x * self.x + self.y * self.y
        if len_sq == 0.0:
            self.x = 0.0
            self.y = 0.0
        else:
            inv_len = 1.0 / math.sqrt(len_sq)
            self.x *= inv_len
            self.y *= inv_len

    def dot(self, other: "Vec2") -> float:
        return self.x * other.x + self.y * other.y

    def cross(self, other: "Vec2") -> float:
        return self.x * other.y - self.y * other.x

    def distance_to(self, other: "Vec2") -> float:
        return math.hypot(self.x - other.x, self.y - other.y)

    def distance_sq_to(self, other: "Vec2") -> float:
        dx = self.x - other.x
        dy = self.y - other.y
        return dx * dx + dy * dy

    def lerp(self, other: "Vec2", t: float) -> "Vec2":
        return Vec2(
            self.x + (other.x - self.x) * t,
            self.y + (other.y - self.y) * t,
        )

    def clamp_length(self, max_len: float) -> "Vec2":
        len_sq = self.x * self.x + self.y * self.y
        if len_sq > max_len * max_len:
            inv_len = max_len / math.sqrt(len_sq)
            return Vec2(self.x * inv_len, self.y * inv_len)
        return Vec2(self.x, self.y)

    def rotate(self, angle_rad: float) -> "Vec2":
        cos_v = math.cos(angle_rad)
        sin_v = math.sin(angle_rad)
        return Vec2(
            self.x * cos_v - self.y * sin_v,
            self.x * sin_v + self.y * cos_v,
        )

    def angle(self) -> float:
        return math.atan2(self.y, self.x)

    def angle_to(self, other: "Vec2") -> float:
        return math.atan2(other.y - self.y, other.x - self.x)

    def reflect(self, normal: "Vec2") -> "Vec2":
        dot_val = self.x * normal.x + self.y * normal.y
        return Vec2(self.x - 2.0 * dot_val * normal.x, self.y - 2.0 * dot_val * normal.y)

    def project(self, onto: "Vec2") -> "Vec2":
        dot_val = self.x * onto.x + self.y * onto.y
        len_sq = onto.x * onto.x + onto.y * onto.y
        if len_sq == 0.0:
            return Vec2(0.0, 0.0)
        scale = dot_val / len_sq
        return Vec2(onto.x * scale, onto.y * scale)

    def perpendicular(self) -> "Vec2":
        return Vec2(-self.y, self.x)

    def to_tuple(self) -> tuple:
        return (self.x, self.y)

    def to_int_tuple(self) -> tuple:
        return (int(self.x), int(self.y))

    @staticmethod
    def zero() -> "Vec2":
        return Vec2(0.0, 0.0)

    @staticmethod
    def one() -> "Vec2":
        return Vec2(1.0, 1.0)

    @staticmethod
    def up() -> "Vec2":
        return Vec2(0.0, -1.0)

    @staticmethod
    def down() -> "Vec2":
        return Vec2(0.0, 1.0)

    @staticmethod
    def left() -> "Vec2":
        return Vec2(-1.0, 0.0)

    @staticmethod
    def right() -> "Vec2":
        return Vec2(1.0, 0.0)

    @staticmethod
    def from_angle(angle_rad: float) -> "Vec2":
        return Vec2(math.cos(angle_rad), math.sin(angle_rad))

    def copy(self) -> "Vec2":
        return Vec2(self.x, self.y)
