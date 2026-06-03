import math
import random

import pygame

__all__ = ["ScreenShake"]


class ScreenShake:
    __slots__ = ("intensity", "duration", "timer", "frequency")

    def __init__(self) -> None:
        self.intensity = 0.0
        self.duration = 0.0
        self.timer = 0.0
        self.frequency = 30.0

    def start(self, intensity: float, duration: float) -> None:
        self.intensity = intensity
        self.duration = duration
        self.timer = 0.0

    def update(self, dt: float) -> None:
        if self.duration <= 0.0:
            return
        self.timer += dt
        if self.timer >= self.duration:
            self.duration = 0.0
            self.intensity = 0.0

    def get_offset(self) -> tuple:
        if self.duration <= 0.0:
            return (0.0, 0.0)
        progress = self.timer / self.duration
        decay = max(0.0, 1.0 - progress)
        amp = self.intensity * decay
        return (
            (random.random() - 0.5) * amp * 2.0,
            (random.random() - 0.5) * amp * 2.0,
        )
