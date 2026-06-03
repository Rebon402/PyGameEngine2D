import math
import random

import pygame

from engine.math.vec2 import Vec2

__all__ = ["Room", "DungeonGenerator"]


class Room:
    __slots__ = ("x", "y", "width", "height", "connections")

    def __init__(self, x: int, y: int, width: int, height: int) -> None:
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.connections: list[Room] = []

    @property
    def rect(self) -> pygame.FRect:
        return pygame.FRect(self.x, self.y, self.width, self.height)

    @property
    def center(self) -> Vec2:
        return Vec2(self.x + self.width / 2.0, self.y + self.height / 2.0)

    def overlaps(self, other: "Room", padding: int = 1) -> bool:
        return not (
            self.x + self.width + padding <= other.x
            or other.x + other.width + padding <= self.x
            or self.y + self.height + padding <= other.y
            or other.y + other.height + padding <= self.y
        )


class DungeonGenerator:
    __slots__ = ("_seed", "_rooms", "_corridors")

    def __init__(self, seed: int = 0) -> None:
        self._seed = seed
        self._rooms: list[Room] = []
        self._corridors: list[tuple] = []

    def generate(self, map_width: int, map_height: int, room_count: int, min_size: int, max_size: int) -> list[list[str]]:
        rng = random.Random(self._seed)
        self._rooms = []
        self._corridors = []
        grid = [["wall" for _ in range(map_width)] for _ in range(map_height)]
        attempts = 0
        while len(self._rooms) < room_count and attempts < room_count * 100:
            rw = rng.randint(min_size, max_size)
            rh = rng.randint(min_size, max_size)
            rx = rng.randint(1, max(1, map_width - rw - 1))
            ry = rng.randint(1, max(1, map_height - rh - 1))
            room = Room(rx, ry, rw, rh)
            if any(room.overlaps(existing) for existing in self._rooms):
                attempts += 1
                continue
            self._rooms.append(room)
            for y in range(ry, ry + rh):
                for x in range(rx, rx + rw):
                    if 0 <= x < map_width and 0 <= y < map_height:
                        grid[y][x] = "floor"
        if len(self._rooms) > 1:
            self._connect_rooms(grid, map_width, map_height)
        return grid

    def get_rooms(self) -> list[Room]:
        return list(self._rooms)

    def get_spawn_points(self, count: int) -> list[Vec2]:
        if not self._rooms:
            return []
        pts = []
        for room in self._rooms:
            pts.append(room.center)
        return pts[:count]

    def _connect_rooms(self, grid, map_width: int, map_height: int) -> None:
        connected = [self._rooms[0]]
        unconnected = self._rooms[1:]
        while unconnected:
            closest_room = None
            closest_end = None
            min_dist = float("inf")
            for ur in unconnected:
                for cr in connected:
                    d = ur.center.distance_to(cr.center)
                    if d < min_dist:
                        min_dist = d
                        closest_room = ur
                        closest_end = cr.center
            if closest_room and closest_end:
                start = closest_end
                end = closest_room.center
                sx = int(max(0, min(map_width - 1, start.x)))
                sy = int(max(0, min(map_height - 1, start.y)))
                tx = int(max(0, min(map_width - 1, end.x)))
                ty = int(max(0, min(map_height - 1, end.y)))
                cx, cy = sx, sy
                while cx != tx:
                    cy = min(max(sy, 0), map_height - 1)
                    for oy in range(-1, 2):
                        ccy = cy + oy
                        if 0 <= ccy < map_height:
                            for ox in range(-1, 2):
                                ccx = cx + ox
                                if 0 <= ccx < map_width:
                                    grid[ccy][ccx] = "floor"
                    cx += 1 if tx > cx else -1
                cx = tx
                while cy != ty:
                    for ox in range(-1, 2):
                        ccx = cx + ox
                        if 0 <= ccx < map_width:
                            for oy in range(-1, 2):
                                ccy = cy + oy
                                if 0 <= ccy < map_height:
                                    grid[ccy][ccx] = "floor"
                    cy += 1 if ty > cy else -1
