import math

try:
    import numpy as np
    _NUMPY = True
except ImportError:
    _NUMPY = False

try:
    from noise import pnoise2, snoise2 as _noise_pnoise2, snoise2
    _NOISE_LIB = True
except ImportError:
    _NOISE_LIB = False

import random

from engine.math.vec2 import Vec2

__all__ = ["NoiseGenerator"]


class NoiseGenerator:
    __slots__ = ("_seed", "_use_native", "_rand_table")

    def __init__(self, seed: int = 0) -> None:
        self._seed = seed
        self._use_native = _NOISE_LIB
        self._rand_table = [0.0] * 256
        rng = random.Random(seed)
        for i in range(256):
            self._rand_table[i] = rng.uniform(-1.0, 1.0)

    def _smoothstep(self, t: float) -> float:
        return t * t * (3.0 - 2.0 * t)

    def _value_noise_2d(self, x: float, y: float) -> float:
        xi = int(x) & 255
        yi = int(y) & 255
        xf = x - int(x)
        yf = y - int(y)
        u = self._smoothstep(xf)
        v = self._smoothstep(yf)
        a = self._rand_table[(xi + self._rand_table[yi & 255] * 57) & 255]
        b = self._rand_table[((xi + 1) + self._rand_table[yi & 255] * 57) & 255]
        c = self._rand_table[(xi + self._rand_table[((yi + 1)) & 255] * 57) & 255]
        d = self._rand_table[((xi + 1) + self._rand_table[((yi + 1)) & 255] * 57) & 255]
        return a + u * (b - a) + v * (c - a) + u * v * (a - b - c + d)

    def perlin2d(self, x: float, y: float, octaves: int = 1, persistence: float = 0.5, lacunarity: float = 2.0) -> float:
        if self._use_native:
            return _noise_pnoise2(x, y, octaves=octaves, persistence=persistence, lacunarity=lacunarity, base=self._seed)
        value = 0.0
        amplitude = 1.0
        frequency = 1.0
        max_val = 0.0
        for _ in range(octaves):
            value += self._value_noise_2d(x * frequency, y * frequency) * amplitude
            max_val += amplitude
            amplitude *= persistence
            frequency *= lacunarity
        if max_val != 0.0:
            value /= max_val
        return value

    def simplex2d(self, x: float, y: float) -> float:
        if self._use_native:
            return snoise2(x + self._seed * 0.1, y + self._seed * 0.1)
        return self.perlin2d(x, y)

    def heightmap(self, width: int, height: int, scale: float = 0.1, octaves: int = 4, persistence: float = 0.5, lacunarity: float = 2.0) -> list[list[float]]:
        if _NUMPY:
            xs = np.linspace(0, width * scale, width)
            ys = np.linspace(0, height * scale, height)
            xv, yv = np.meshgrid(xs, ys)

            def _sample(x, y):
                return self.perlin2d(float(x), float(y), octaves, persistence, lacunarity)

            fv = np.vectorize(_sample)
            arr = fv(xv, yv)
            arr_min = float(arr.min())
            arr_max = float(arr.max())
            if arr_max > arr_min:
                arr = (arr - arr_min) / (arr_max - arr_min)
            else:
                arr.fill(0.5)
            return arr.tolist()
        return [
            [
                self.perlin2d(x * scale, y * scale, octaves, persistence, lacunarity)
                for x in range(width)
            ]
            for y in range(height)
        ]
