import math

import pygame

__all__ = ["SpatialHash"]


class SpatialHash:
    __slots__ = ("_cell_size", "_cells", "_inv_cell")

    def __init__(self, cell_size: float = 64.0) -> None:
        self._cell_size = cell_size
        self._cells: dict[tuple, list] = {}
        self._inv_cell = 1.0 / cell_size

    def _hash(self, x: float, y: float) -> tuple:
        return (int(x * self._inv_cell), int(y * self._inv_cell))

    def insert(self, entity, rect: pygame.FRect) -> None:
        min_cx = int(rect.x * self._inv_cell)
        min_cy = int(rect.y * self._inv_cell)
        max_cx = int((rect.x + rect.w) * self._inv_cell)
        max_cy = int((rect.y + rect.h) * self._inv_cell)
        for cx in range(min_cx, max_cx + 1):
            for cy in range(min_cy, max_cy + 1):
                key = (cx, cy)
                bucket = self._cells.get(key)
                if bucket is None:
                    bucket = []
                    self._cells[key] = bucket
                bucket.append(entity)

    def query(self, rect: pygame.FRect) -> set:
        result: set = set()
        min_cx = int(rect.x * self._inv_cell)
        min_cy = int(rect.y * self._inv_cell)
        max_cx = int((rect.x + rect.w) * self._inv_cell)
        max_cy = int((rect.y + rect.h) * self._inv_cell)
        for cx in range(min_cx, max_cx + 1):
            for cy in range(min_cy, max_cy + 1):
                bucket = self._cells.get((cx, cy))
                if bucket:
                    for e in bucket:
                        result.add(e)
        return result

    def query_point(self, point: Vec2) -> list:
        key = self._hash(point.x, point.y)
        bucket = self._cells.get(key)
        if bucket:
            return list(bucket)
        return []

    def query_radius(self, center: Vec2, radius: float) -> set:
        result: set = set()
        r_sq = radius * radius
        min_cx = int((center.x - radius) * self._inv_cell)
        min_cy = int((center.y - radius) * self._inv_cell)
        max_cx = int((center.x + radius) * self._inv_cell)
        max_cy = int((center.y + radius) * self._inv_cell)
        for cx in range(min_cx, max_cx + 1):
            for cy in range(min_cy, max_cy + 1):
                bucket = self._cells.get((cx, cy))
                if bucket:
                    for e in bucket:
                        pos = e.transform.position
                        dx = pos.x - center.x
                        dy = pos.y - center.y
                        if dx * dx + dy * dy <= r_sq:
                            result.add(e)
        return result

    def clear(self) -> None:
        self._cells.clear()

    def rebuild(self, entities: list) -> None:
        self._cells.clear()
        for entity in entities:
            if not entity.active:
                continue
            collider = entity.get_component(Collider)
            if collider and collider.enabled:
                rect = collider.get_world_rect(entity.transform)
                self.insert(entity, rect)


from engine.ecs.components import Collider
