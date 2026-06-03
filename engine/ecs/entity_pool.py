__all__ = ["EntityPool"]


class EntityPool:
    __slots__ = ("_pool", "_factory", "_active", "_reset_fn")

    def __init__(self, factory: callable, reset_fn: callable = None, max_size: int = 256) -> None:
        self._pool: list = []
        self._factory = factory
        self._active: set = set()
        self._reset_fn = reset_fn

    def acquire(self, name: str = "", tag: str = "") -> object:
        from engine.ecs.components import Transform

        if self._pool:
            entity = self._pool.pop()
        else:
            entity = self._factory(name)
        entity.name = name
        entity.tag = tag
        entity.active = True
        entity._parent = None
        entity._children = []
        entity._components = {}
        entity._scripts = []
        entity._started = False
        entity.transform.position = Transform().position.__class__()
        entity.transform.scale = Transform().scale.__class__(1.0, 1.0)
        entity.transform.rotation = 0.0
        entity.transform._cos = 1.0
        entity.transform._sin = 0.0
        entity.transform.enabled = True
        self._active.add(entity.id)
        return entity

    def release(self, entity: object) -> None:
        if entity.id not in self._active:
            return
        self._active.discard(entity.id)
        entity.active = False
        if self._reset_fn:
            self._reset_fn(entity)
        entity._components.clear()
        entity._scripts.clear()
        entity._children.clear()
        entity._parent = None
        entity.scene = None
        self._pool.append(entity)

    def release_all(self) -> None:
        entities = list(self._active)
        self._active.clear()
        for e in entities:
            e.active = False
            if self._reset_fn:
                self._reset_fn(e)
            e._components.clear()
            e._scripts.clear()
            e._children.clear()
            e._parent = None
            e.scene = None
            self._pool.append(e)

    @property
    def active_count(self) -> int:
        return len(self._active)

    def prewarm(self, count: int) -> None:
        for _ in range(count):
            self._pool.append(self._factory())
