import os
import sys
import time

import pygame

try:
    from loguru import logger as _logger
    _LOGURU = True
except ImportError:
    _LOGURU = False
    import logging

    _logger = logging.getLogger("engine")

try:
    import psutil
    _process = psutil.Process()
    _PSUTIL = True
except ImportError:
    _PSUTIL = False

__all__ = ["DebugOverlay"]


class DebugOverlay:
    __slots__ = ("_font", "_enabled", "_last_time", "_frames", "_fps")

    def __init__(self) -> None:
        self._font = None
        self._enabled = False
        self._last_time = time.perf_counter()
        self._frames = 0
        self._fps = 0.0

    def enable(self) -> None:
        self._enabled = True
        try:
            pygame.font.init()
            self._font = pygame.font.SysFont("Consolas", 14)
        except Exception:
            self._font = None

    def disable(self) -> None:
        self._enabled = False

    def toggle(self) -> None:
        if self._enabled:
            self.disable()
        else:
            self.enable()

    def update(self, dt: float) -> None:
        self._frames += 1
        now = time.perf_counter()
        elapsed = now - self._last_time
        if elapsed >= 0.5:
            self._fps = self._frames / elapsed
            self._frames = 0
            self._last_time = now

    def draw(self, surface: pygame.Surface, engine) -> None:
        if not self._enabled or not self._font:
            return
        lines = [f"FPS: {self._fps:.1f}"]
        mem = self.get_memory_mb()
        cpu = self.get_cpu_percent()
        lines.append(f"RAM: {mem:.1f} MB")
        lines.append(f"CPU: {cpu:.1f}%")
        if engine and hasattr(engine, "_scene_manager") and engine._scene_manager.current:
            sc = engine._scene_manager.current
            lines.append(f"Entities: {len(sc._entities)}")
        if engine and hasattr(engine, "_physics") and engine._physics:
            lines.append(f"Collisions: {len(engine._physics.get_collisions())}")
        y = 8
        for line in lines:
            try:
                text_surf = self._font.render(line, True, (255, 255, 255))
                surface.blit(text_surf, (8, y))
                y += 18
            except Exception:
                pass

    def get_memory_mb(self) -> float:
        if _PSUTIL:
            try:
                return _process.memory_info().rss / (1024 * 1024)
            except Exception:
                return 0.0
        return 0.0

    def get_cpu_percent(self) -> float:
        if _PSUTIL:
            try:
                return _process.cpu_percent(interval=None)
            except Exception:
                return 0.0
        return 0.0
