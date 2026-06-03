import pygame

__all__ = ["Tile"]


class Tile:
    __slots__ = ("gid", "surface", "flags", "properties")

    def __init__(self) -> None:
        self.gid = 0
        self.surface = None
        self.flags = 0
        self.properties = {}
