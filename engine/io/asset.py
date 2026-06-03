__all__ = ["LRUNode", "LRUCache", "AssetManager"]


class _LRUNode:
    __slots__ = ("key", "value", "prev", "next", "size_bytes")

    def __init__(self, key, value, size_bytes: int = 0) -> None:
        self.key = key
        self.value = value
        self.prev = None
        self.next = None
        self.size_bytes = size_bytes


class LRUCache:
    __slots__ = ("_cap", "_map", "_head", "_tail", "_size_bytes", "_max_bytes")

    def __init__(self, capacity: int = 128, max_bytes: int = 128 * 1024 * 1024) -> None:
        self._cap = capacity
        self._map: dict = {}
        self._head = _LRUNode("__head__", None)
        self._tail = _LRUNode("__tail__", None)
        self._head.next = self._tail
        self._tail.prev = self._head
        self._size_bytes = 0
        self._max_bytes = max_bytes

    def get(self, key):
        node = self._map.get(key)
        if node is None:
            return None
        self._move_front(node)
        return node.value

    def put(self, key, value, size_bytes: int = 0) -> None:
        existing = self._map.get(key)
        if existing:
            existing.value = value
            self._move_front(existing)
            delta = size_bytes - existing.size_bytes
            existing.size_bytes = size_bytes
            self._size_bytes += delta
            self._evict()
            return
        node = _LRUNode(key, value, size_bytes)
        self._map[key] = node
        self._insert_after_head(node)
        self._size_bytes += size_bytes
        self._evict()

    def remove(self, key) -> None:
        node = self._map.pop(key, None)
        if node:
            prev_n = node.prev
            next_n = node.next
            if prev_n:
                prev_n.next = next_n
            if next_n:
                next_n.prev = prev_n
            self._size_bytes -= node.size_bytes

    def _evict(self) -> None:
        while len(self._map) > self._cap or self._size_bytes > self._max_bytes:
            if self._tail.prev is self._head:
                break
            evict = self._tail.prev
            self._map.pop(evict.key, None)
            prev_n = evict.prev
            if prev_n:
                prev_n.next = self._tail
            self._tail.prev = prev_n
            self._size_bytes -= evict.size_bytes

    def _move_front(self, node: _LRUNode) -> None:
        prev_n = node.prev
        next_n = node.next
        if prev_n:
            prev_n.next = next_n
        if next_n:
            next_n.prev = prev_n
        self._insert_after_head(node)

    def _insert_after_head(self, node: _LRUNode) -> None:
        after = self._head.next
        if after is None:
            return
        self._head.next = node
        node.prev = self._head
        node.next = after
        after.prev = node

    def clear(self) -> None:
        self._map.clear()
        self._head.next = self._tail
        self._tail.prev = self._head
        self._size_bytes = 0

    @property
    def used_bytes(self) -> int:
        return self._size_bytes

    @property
    def used_mb(self) -> float:
        return self._size_bytes / (1024 * 1024)


class AssetManager:
    __slots__ = ("_cache", "_loaders", "_base_path")

    def __init__(self, base_path: str = "assets", max_bytes: int = 128 * 1024 * 1024) -> None:
        self._cache = LRUCache(max_bytes=max_bytes)
        self._base_path = base_path
        self._loaders: dict[str, callable] = {
            ".png": self._load_image,
            ".jpg": self._load_image,
            ".jpeg": self._load_image,
            ".bmp": self._load_image,
            ".gif": self._load_image,
            ".wav": self._load_sound,
            ".ogg": self._load_sound,
            ".mp3": self._load_sound,
            ".json": self._load_json,
            ".tmx": self._load_tmx_path,
        }

    def register_loader(self, ext: str, fn: callable) -> None:
        self._loaders[ext.lower()] = fn

    def _resolve(self, path: str) -> str:
        import os

        if not os.path.isabs(path):
            path = os.path.join(self._base_path, path)
        return path

    def _load_image(self, path: str):
        import pygame

        surf = pygame.image.load(path).convert_alpha()
        size = surf.get_width() * surf.get_height() * 4
        return surf, size

    def _load_sound(self, path: str):
        import pygame

        snd = pygame.mixer.Sound(path)
        size = 1024 * 1024
        return snd, size

    def _load_json(self, path: str):
        import json

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        size = len(json.dumps(data).encode("utf-8"))
        return data, size

    def _load_tmx_path(self, path: str):
        import os

        return path, 0

    def load(self, path: str):
        ext = __import__("os").path.splitext(path)[1].lower()
        if not ext:
            raise ValueError(f"No extension for asset path: {path}")
        full_path = self._resolve(path)
        cached = self._cache.get(full_path)
        if cached is not None:
            return cached
        loader = self._loaders.get(ext)
        if not loader:
            raise ValueError(f"No loader for extension {ext}")
        value, size_bytes = loader(full_path)
        self._cache.put(full_path, value, size_bytes)
        return value

    def load_font(self, path: str, size: int):
        import pygame

        key = f"{path}:{size}"
        cached = self._cache.get(key)
        if cached is not None:
            return cached
        full_path = self._resolve(path)
        font = pygame.font.Font(full_path, size)
        self._cache.put(key, font, 0)
        return font

    def unload(self, path: str) -> None:
        full_path = self._resolve(path)
        self._cache.remove(full_path)

    def preload(self, paths: list[str]) -> None:
        for p in paths:
            try:
                self.load(p)
            except Exception:
                pass

    def clear(self) -> None:
        self._cache.clear()

    @property
    def cache_usage_mb(self) -> float:
        return self._cache.used_mb
