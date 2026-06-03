from engine.scene.scene import Scene

__all__ = ["SceneManager"]


class SceneManager:
    __slots__ = ("_scenes", "_current", "_pending", "_transitioning", "_transition", "_engine")

    def __init__(self, engine=None) -> None:
        self._scenes: dict[str, Scene] = {}
        self._current: Scene | None = None
        self._pending: Scene | None = None
        self._transitioning = False
        self._transition = None
        self._engine = engine

    def add_scene(self, scene: Scene) -> None:
        scene._engine = self._engine
        self._scenes[scene.name] = scene

    def switch(self, name: str, data=None) -> None:
        scene = self._scenes.get(name)
        if not scene:
            return
        if self._current:
            self._current.on_exit()
        self._current = scene
        self._current._engine = self._engine
        self._current.on_enter()

    def update(self, dt: float) -> None:
        if self._current:
            self._current._process_destroy_queue()
            self._current.on_update(dt)

    def draw(self, renderer) -> None:
        if self._current:
            self._current.on_draw(renderer)

    @property
    def current(self) -> Scene | None:
        return self._current
