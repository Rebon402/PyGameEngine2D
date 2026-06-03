import random

import pygame

__all__ = ["ScreenFlash"]


class ScreenFlash:
    __slots__ = ("_color", "_duration", "_timer", "active")

    def __init__(self) -> None:
        self._color = (255, 255, 255)
        self._duration = 0.1
        self._timer = 0.0
        self.active = False

    def trigger(self, color: tuple, duration: float) -> None:
        self._color = color
        self._duration = duration
        self._timer = 0.0
        self.active = True

    def update(self, dt: float) -> None:
        if not self.active:
            return
        self._timer += dt
        if self._timer >= self._duration:
            self.active = False
            self._timer = self._duration

    def draw(self, surface: pygame.Surface) -> None:
        if not self.active:
            return
        alpha = 1.0 - self._timer / self._duration
        s = pygame.Surface((surface.get_width(), surface.get_height()), pygame.SRCALPHA)
        c = self._color
        s.fill((c[0], c[1], c[2], int(255 * alpha)))
        surface.blit(s, (0, 0))
