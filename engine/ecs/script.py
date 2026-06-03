from engine.ecs.components import AnimatedSprite, Collider, ParticleEmitter, RigidBody, Sprite, Transform

__all__ = ["Script"]


class Script:
    __slots__ = ("_entity", "_scene", "_engine", "enabled")

    def __init__(self) -> None:
        self._entity = None
        self._scene = None
        self._engine = None
        self.enabled = True

    def on_start(self) -> None:
        pass

    def on_update(self, dt: float) -> None:
        pass

    def on_destroy(self) -> None:
        pass

    def on_collision(self, other, info) -> None:
        pass

    def on_trigger_enter(self, other) -> None:
        pass

    def on_trigger_exit(self, other) -> None:
        pass

    @property
    def entity(self):
        return self._entity

    @property
    def scene(self):
        return self._scene

    @property
    def engine(self):
        return self._engine
