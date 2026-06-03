import pygame

__all__ = ["TileChunk"]


class TileChunk:
    __slots__ = ("x", "y", "width", "height", "tiles", "surface", "dirty", "world_rect")

    def __init__(self, x: int, y: int, width: int, height: int) -> None:
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.tiles = [None] * (width * height)
        self.surface = pygame.Surface((width, height), pygame.SRCALPHA)
        self.dirty = True
        self.world_rect = pygame.FRect(0.0, 0.0, 0.0, 0.0)
