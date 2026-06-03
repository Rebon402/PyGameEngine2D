import json

try:
    import numpy as np
    _NUMPY = True
except ImportError:
    _NUMPY = False

import pygame

from engine.utils.color_utils import lerp_color

__all__ = ["SpriteSheet"]


class SpriteSheet:
    __slots__ = ("surface", "frames", "_cache")

    def __init__(self, surface: pygame.Surface) -> None:
        self.surface = surface
        self.frames: dict[str, pygame.Rect] = {}
        self._cache: dict[str, pygame.Surface] = {}

    def add_frame(self, name: str, x: int, y: int, w: int, h: int) -> None:
        self.frames[name] = pygame.Rect(x, y, w, h)

    def get_frame(self, name: str) -> pygame.Surface:
        cached = self._cache.get(name)
        if cached is not None:
            return cached
        rect = self.frames.get(name)
        if rect is None:
            return self.surface
        subsurf = self.surface.subsurface(rect)
        if _NUMPY:
            try:
                arr = pygame.surfarray.pixels_alpha(subsurf)
                if arr is not None:
                    has_alpha = arr.any()
                    del arr
                    if not has_alpha:
                        converted = subsurf.copy().convert_alpha()
                        self._cache[name] = converted
                        return converted
            except Exception:
                pass
        self._cache[name] = subsurf.copy().convert_alpha()
        return self._cache[name]

    def get_animation(self, prefix: str, count: int) -> list[pygame.Surface]:
        frames = []
        for i in range(count):
            name = f"{prefix}{i}"
            frames.append(self.get_frame(name))
        return frames

    @classmethod
    def from_grid(cls, surface: pygame.Surface, frame_w: int, frame_h: int, names: list[str] = None) -> "SpriteSheet":
        sheet = cls(surface)
        cols = surface.get_width() // frame_w
        rows = surface.get_height() // frame_h
        idx = 0
        for r in range(rows):
            for c in range(cols):
                if names and idx < len(names):
                    name = names[idx]
                else:
                    name = f"frame_{idx}"
                sheet.add_frame(name, c * frame_w, r * frame_h, frame_w, frame_h)
                idx += 1
        return sheet

    @classmethod
    def from_json(cls, surface: pygame.Surface, json_path: str) -> "SpriteSheet":
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        sheet = cls(surface)
        frames = data.get("frames", {})
        for name, frame_data in frames.items():
            frame = frame_data.get("frame", {})
            x = frame.get("x", 0)
            y = frame.get("y", 0)
            w = frame.get("w", 0)
            h = frame.get("h", 0)
            sheet.add_frame(name, x, y, w, h)
        return sheet

    def save_frame_as_surface(self, name: str) -> pygame.Surface:
        return self.get_frame(name).copy().convert_alpha()
