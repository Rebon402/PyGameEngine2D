__all__ = ["ObjectPool"]


class ObjectPool:
    __slots__ = ("_pool", "_factory", "_reset_fn", "_max_size")

    def __init__(self, factory: callable, reset_fn: callable = None, max_size: int = 256) -> None:
        self._pool: list = []
        self._factory = factory
        self._reset_fn = reset_fn
        self._max_size = max_size

    def acquire(self) -> object:
        if self._pool:
            obj = self._pool.pop()
            if self._reset_fn:
                self._reset_fn(obj)
            return obj
        return self._factory()

    def release(self, obj: object) -> None:
        if self._reset_fn:
            self._reset_fn(obj)
        if len(self._pool) < self._max_size:
            self._pool.append(obj)

    def release_all(self, objects: list) -> None:
        for obj in objects:
            if self._reset_fn:
                self._reset_fn(obj)
            if len(self._pool) < self._max_size:
                self._pool.append(obj)

    def prewarm(self, count: int) -> None:
        for _ in range(count):
            self._pool.append(self._factory())

    @property
    def size(self) -> int:
        return len(self._pool)
