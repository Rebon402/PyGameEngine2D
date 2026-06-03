import heapq
import math

try:
    import numpy as np
    _NUMPY = True
except ImportError:
    _NUMPY = False

from engine.math.vec2 import Vec2

__all__ = ["Grid", "_Node", "AStarPathfinder"]


class Grid:
    __slots__ = ("width", "height", "_data")

    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        if _NUMPY:
            self._data = np.full((height, width), 1, dtype=np.uint8)
        else:
            self._data = bytearray([1] * (width * height))

    def set_walkable(self, x: int, y: int, walkable: bool) -> None:
        if 0 <= x < self.width and 0 <= y < self.height:
            if _NUMPY:
                self._data[y, x] = 1 if walkable else 0
            else:
                self._data[y * self.width + x] = 1 if walkable else 0

    def is_walkable(self, x: int, y: int) -> bool:
        if not (0 <= x < self.width and 0 <= y < self.height):
            return False
        if _NUMPY:
            return bool(self._data[y, x])
        return bool(self._data[y * self.width + x])

    def set_rect_walkable(self, x: int, y: int, w: int, h: int, walkable: bool) -> None:
        val = 1 if walkable else 0
        if _NUMPY:
            y2 = min(y + h, self.height)
            x2 = min(x + w, self.width)
            for yy in range(y, y2):
                for xx in range(x, x2):
                    self._data[yy, xx] = val
        else:
            for yy in range(y, min(y + h, self.height)):
                for xx in range(x, min(x + w, self.width)):
                    self._data[yy * self.width + xx] = val

    @classmethod
    def from_tilemap(cls, tile_layer, blocked_gids: set) -> "Grid":
        w = tile_layer.width * tile_layer.tile_width
        h = tile_layer.height * tile_layer.tile_height
        g = cls(w, h)
        for (cx, cy), chunk in tile_layer.chunks.items():
            for idx, gid in enumerate(chunk.tiles):
                if gid not in blocked_gids:
                    continue
                lx = idx % chunk.width
                ly = idx // chunk.width
                wx = cx * chunk.width * tile_layer.tile_width + lx * tile_layer.tile_width
                wy = cy * chunk.height * tile_layer.tile_height + ly * tile_layer.tile_height
                g.set_rect_walkable(wx, wy, tile_layer.tile_width, tile_layer.tile_height, False)
        return g

    def resize(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        if _NUMPY:
            self._data = np.full((height, width), 1, dtype=np.uint8)
        else:
            self._data = bytearray([1] * (width * height))


class _Node:
    __slots__ = ("x", "y", "g", "h", "f", "parent")

    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y
        self.g = 0.0
        self.h = 0.0
        self.f = 0.0
        self.parent: _Node | None = None

    def __lt__(self, other: "_Node") -> bool:
        return self.f < other.f


class AStarPathfinder:
    __slots__ = ("grid", "diagonal", "heuristic")

    def __init__(self, grid: Grid, diagonal: bool = True, heuristic: str = "manhattan") -> None:
        self.grid = grid
        self.diagonal = diagonal
        self.heuristic = heuristic

    def _calc_h(self, x: int, y: int, end: tuple) -> float:
        ex, ey = end
        if self.heuristic == "euclidean":
            return math.sqrt((x - ex) ** 2 + (y - ey) ** 2)
        if self.heuristic == "chebyshev":
            return max(abs(x - ex), abs(y - ey))
        return abs(x - ex) + abs(y - ey)

    def _neighbors(self, node: _Node) -> list[tuple[int, int]]:
        result = []
        x, y = node.x, node.y
        if self.grid.is_walkable(x, y - 1):
            result.append((x, y - 1))
        if self.grid.is_walkable(x, y + 1):
            result.append((x, y + 1))
        if self.grid.is_walkable(x - 1, y):
            result.append((x - 1, y))
        if self.grid.is_walkable(x + 1, y):
            result.append((x + 1, y))
        if self.diagonal:
            if self.grid.is_walkable(x - 1, y - 1):
                result.append((x - 1, y - 1))
            if self.grid.is_walkable(x + 1, y - 1):
                result.append((x + 1, y - 1))
            if self.grid.is_walkable(x - 1, y + 1):
                result.append((x - 1, y + 1))
            if self.grid.is_walkable(x + 1, y + 1):
                result.append((x + 1, y + 1))
        return result

    def find_path(self, start: tuple, end: tuple) -> list[tuple] | None:
        sx, sy = start
        ex, ey = end
        if not self.grid.is_walkable(ex, ey):
            return None
        open_set: list[_Node] = []
        open_map: dict[tuple, _Node] = {}
        closed: set = set()
        start_node = _Node(sx, sy)
        start_node.g = 0.0
        start_node.h = self._calc_h(sx, sy, end)
        start_node.f = start_node.h
        heapq.heappush(open_set, start_node)
        open_map[(sx, sy)] = start_node
        while open_set:
            current = heapq.heappop(open_set)
            del open_map[(current.x, current.y)]
            closed.add((current.x, current.y))
            if current.x == ex and current.y == ey:
                path = []
                node = current
                while node:
                    path.append((node.x, node.y))
                    node = node.parent
                return list(reversed(path))
            for nx, ny in self._neighbors(current):
                if (nx, ny) in closed:
                    continue
                dx = 1.0 if nx != current.x else 0.0
                dy = 1.0 if ny != current.y else 0.0
                move_cost = math.sqrt(dx * dx + dy * dy)
                neighbor_g = current.g + move_cost
                existing = open_map.get((nx, ny))
                if existing and neighbor_g >= existing.g:
                    continue
                neighbor = existing if existing else _Node(nx, ny)
                neighbor.g = neighbor_g
                neighbor.h = self._calc_h(nx, ny, end)
                neighbor.f = neighbor.g + neighbor.h
                neighbor.parent = current
                if not existing:
                    open_map[(nx, ny)] = neighbor
                    heapq.heappush(open_set, neighbor)
        return None
