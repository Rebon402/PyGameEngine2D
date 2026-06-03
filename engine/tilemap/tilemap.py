import math

try:
    import pytmx
    _PYTMX = True
except ImportError:
    _PYTMX = False

try:
    import pyscroll
    _PYSCROLL = True
except ImportError:
    _PYSCROLL = False

import pygame

from engine.math.vec2 import Vec2

__all__ = ["Tile", "TileChunk", "TileLayer", "TileMap"]


class Tile:
    __slots__ = ("gid", "surface", "flags", "properties")

    def __init__(self) -> None:
        self.gid = 0
        self.surface: pygame.Surface | None = None
        self.flags = 0
        self.properties: dict = {}


class TileChunk:
    __slots__ = ("x", "y", "width", "height", "tiles", "surface", "dirty", "world_rect")

    def __init__(self, x: int, y: int, width: int, height: int) -> None:
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.tiles: list[int | None] = [None] * (width * height)
        self.surface = pygame.Surface((width, height), pygame.SRCALPHA)
        self.dirty = True
        self.world_rect = pygame.FRect(0, 0, 0, 0)


class TileLayer:
    __slots__ = (
        "name",
        "chunks",
        "tile_width",
        "tile_height",
        "chunk_size",
        "visible",
        "layer_index",
        "tileset",
        "properties",
        "opacity",
    )

    def __init__(self, name: str, tile_width: int, tile_height: int, layer_index: int = 0) -> None:
        self.name = name
        self.chunks: dict[tuple, TileChunk] = {}
        self.tile_width = tile_width
        self.tile_height = tile_height
        self.chunk_size = 16
        self.visible = True
        self.layer_index = layer_index
        self.tileset: dict[int, Tile] = {}
        self.properties: dict = {}
        self.opacity = 1.0

    def _get_or_create_chunk(self, cx: int, cy: int) -> TileChunk:
        chunk = self.chunks.get((cx, cy))
        if chunk is not None:
            return chunk
        chunk = TileChunk(cx, cy, self.chunk_size, self.chunk_size)
        self.chunks[(cx, cy)] = chunk
        return chunk

    def set_tile(self, world_tx: int, world_ty: int, gid: int) -> None:
        cx = world_tx // self.chunk_size
        cy = world_ty // self.chunk_size
        chunk = self._get_or_create_chunk(cx, cy)
        lx = world_tx - cx * self.chunk_size
        ly = world_ty - cy * self.chunk_size
        idx = ly * self.chunk_size + lx
        if idx < len(chunk.tiles):
            chunk.tiles[idx] = gid
            chunk.dirty = True

    def get_tile(self, world_tx: int, world_ty: int):
        cx = world_tx // self.chunk_size
        cy = world_ty // self.chunk_size
        chunk = self.chunks.get((cx, cy))
        if chunk is None:
            return None
        lx = world_tx - cx * self.chunk_size
        ly = world_ty - cy * self.chunk_size
        idx = ly * self.chunk_size + lx
        if idx < len(chunk.tiles):
            return chunk.tiles[idx]
        return None

    def bake_chunk(self, chunk: TileChunk, tile_w: int, tile_h: int) -> None:
        chunk.surface.fill((0, 0, 0, 0))
        for idx, gid in enumerate(chunk.tiles):
            if gid is None or gid == 0:
                continue
            tile = self.tileset.get(gid)
            if not tile or not tile.surface:
                continue
            lx = idx % chunk.width
            ly = idx // chunk.width
            tx = lx * tile_w + tile.surface.get_width() // 2 if tile.surface else lx * tile_w
            ty = ly * tile_h + tile.surface.get_height() // 2 if tile.surface else ly * tile_h
            chunk.surface.blit(tile.surface, (lx * tile_w, ly * tile_h))

    def get_visible_chunks(self, cam_rect: pygame.FRect) -> list[TileChunk]:
        result = []
        min_cx = int(cam_rect.x // (self.chunk_size * self.tile_width)) - 1
        min_cy = int(cam_rect.y // (self.chunk_size * self.tile_height)) - 1
        max_cx = int((cam_rect.x + cam_rect.w) // (self.chunk_size * self.tile_width)) + 1
        max_cy = int((cam_rect.y + cam_rect.h) // (self.chunk_size * self.tile_height)) + 1
        for cx in range(min_cx, max_cx + 1):
            for cy in range(min_cy, max_cy + 1):
                chunk = self.chunks.get((cx, cy))
                if chunk:
                    result.append(chunk)
        return result

    def load_tileset(self, surface: pygame.Surface, tile_w: int, tile_h: int) -> None:
        cols = surface.get_width() // tile_w
        rows = surface.get_height() // tile_h
        idx = 1
        for r in range(rows):
            for c in range(cols):
                tile = Tile()
                tile.gid = idx
                tile.surface = surface.subsurface(pygame.Rect(c * tile_w, r * tile_h, tile_w, tile_h)).convert_alpha()
                self.tileset[idx] = tile
                idx += 1

    def get_tile_world_rect(self, world_tx: int, world_ty: int) -> pygame.FRect:
        return pygame.FRect(world_tx * self.tile_width, world_ty * self.tile_height, self.tile_width, self.tile_height)


class TileMap:
    __slots__ = (
        "layers",
        "tile_width",
        "tile_height",
        "map_width_tiles",
        "map_height_tiles",
        "_pyscroll_renderer",
        "_pyscroll_group",
    )

    def __init__(self) -> None:
        self.layers: dict[str, TileLayer] = {}
        self.tile_width = 16
        self.tile_height = 16
        self.map_width_tiles = 0
        self.map_height_tiles = 0
        self._pyscroll_renderer = None
        self._pyscroll_group = None

    def add_layer(self, name: str, layer_index: int = 0) -> TileLayer:
        layer = TileLayer(name, self.tile_width, self.tile_height, layer_index)
        self.layers[name] = layer
        return layer

    def get_layer(self, name: str) -> TileLayer | None:
        return self.layers.get(name)

    def render(self, renderer, camera) -> None:
        if self._pyscroll_renderer:
            self._pyscroll_renderer.draw(self._pyscroll_group, renderer._screen)
            return
        for layer in self.layers.values():
            if not layer.visible:
                continue
            for chunk in layer.get_visible_chunks(camera.get_view_rect((renderer._config.width, renderer._config.height))):
                if chunk.dirty:
                    layer.bake_chunk(chunk, layer.tile_width, layer.tile_height)
                    chunk.dirty = False
                world_pos = Vec2(
                    chunk.x * chunk.width * layer.tile_width,
                    chunk.y * chunk.height * layer.tile_height,
                )
                renderer.submit(chunk.surface, world_pos, layer.layer_index)

    def load_tmx(self, path: str, assets) -> None:
        if not _PYTMX:
            raise RuntimeError("pytmx not installed")
        tiled_map = pytmx.TiledMap(path)
        self.tile_width = tiled_map.tilewidth
        self.tile_height = tiled_map.height
        self.map_width_tiles = tiled_map.width
        self.map_height_tiles = tiled_map.height
        for tiled_layer in tiled_map.layers:
            layer = self.add_layer(tiled_layer.name, getattr(tiled_layer, "index", 0))
            layer.tile_width = tiled_map.tilewidth
            layer.tile_height = tiled_map.tileheight
            for tx, ty, gid in tiled_layer.tiles():
                if gid:
                    layer.set_tile(tx, ty, gid)
                    tile_props = tiled_map.get_tile_properties_by_gid(gid)
                    if tile_props:
                        tile = layer.tileset.get(gid)
                        if tile:
                            tile.properties = dict(tile_props)
        if _PYSCROLL and hasattr(self, "_pyscroll_group"):
            self._pyscroll_renderer = self.create_pyscroll_renderer(tiled_map, (0, 0, renderer._config.width, renderer._config.height))

    def create_pyscroll_renderer(self, map_data, screen_size) -> object:
        if not _PYSCROLL:
            return None
        data = pyscroll.data.TiledMapData(map_data)
        renderer = pyscroll.BufferedRenderer(data, screen_size)
        self._pyscroll_renderer = renderer
        return renderer

    def get_tile_at_world(self, world_x: float, world_y: float, layer_name: str):
        tx = int(world_x // self.tile_width)
        ty = int(world_y // self.tile_height)
        layer = self.layers.get(layer_name)
        if layer:
            return layer.get_tile(tx, ty)
        return None

    def world_to_tile(self, world_x: float, world_y: float) -> tuple[int, int]:
        return (int(world_x // self.tile_width), int(world_y // self.tile_height))

    def tile_to_world(self, tx: int, ty: int) -> Vec2:
        return Vec2(tx * self.tile_width, ty * self.tile_height)

    def get_collision_rects(self, layer_name: str, solid_gids: set) -> list[pygame.FRect]:
        layer = self.layers.get(layer_name)
        if not layer:
            return []
        rects = []
        for (cx, cy), chunk in layer.chunks.items():
            for idx, gid in enumerate(chunk.tiles):
                if gid not in solid_gids:
                    continue
                lx = idx % chunk.width
                ly = idx // chunk.width
                world_x = cx * chunk.width * layer.tile_width + lx * layer.tile_width
                world_y = cy * chunk.height * layer.tile_height + ly * layer.tile_height
                rects.append(pygame.FRect(world_x, world_y, layer.tile_width, layer.tile_height))
        return rects
