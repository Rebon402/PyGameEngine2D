import math

from engine.ecs.components import AnimatedSprite, ParticleEmitter, RigidBody
from engine.ecs.script import Script
from engine.math.vec2 import Vec2

__all__ = ["CollectibleScript"]


class CollectibleScript(Script):
    __slots__ = ("_value", "_lifetime")

    def __init__(self) -> None:
        super().__init__()
        self._value = 0
        self._lifetime = 0.0

    def on_update(self, dt: float) -> None:
        if not self._entity:
            return
        rb = self._entity.get_component(RigidBody)
        if rb and not rb.is_kinematic:
            rb.velocity = rb.velocity * 0.95
        anim = self._entity.get_component(AnimatedSprite)
        if anim:
            anim.update(dt)
        self._lifetime += dt
        if self._lifetime > 8.0:
            self._entity.active = False
