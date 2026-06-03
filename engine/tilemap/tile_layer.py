import pygame

__all__ = ["TileLayer"]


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
        self.chunks = {}
        self.tile_width = tile_width
        self.tile_height = tile_height
        self.chunk_size = 16
        self.visible = True
        self.layer_index = layer_index
        self.tileset = {}
        self.properties = {}
        self.opacity = 1.0

    def _get_or_create_chunk(self, cx: int, cy: int):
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

    def bake_chunk(self, chunk, tile_w: int, tile_h: int) -> None:
        chunk.surface.fill((0, 0, 0, 0))
        for idx, gid in enumerate(chunk.tiles):
            if gid is None or gid == 0:
                continue
            tile = self.tileset.get(gid)
            if not tile or tile.surface is None:
                continue
            lx = idx % chunk.width
            ly = idx // chunk.width
            chunk.surface.blit(tile.surface, (lx * tile_w, ly * tile_h))

    def get_visible_chunks(self, cam_rect: pygame.FRect) -> list:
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
