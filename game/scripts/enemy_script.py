import math
import random

from engine.ecs.components import RigidBody
from engine.ecs.script import Script
from engine.math.vec2 import Vec2

__all__ = ["EnemyScript"]


class EnemyScript(Script):
    __slots__ = ("_target",)

    def __init__(self) -> None:
        super().__init__()
        self._target = None

    def on_update(self, dt: float) -> None:
        if not self._entity or not self._target:
            return
        target_pos = self._target.transform.position
        rb = self._entity.get_component(RigidBody)
        if rb and not rb.is_kinematic:
            direction = target_pos - self._entity.transform.position
            dist = direction.length()
            if dist > 1.0:
                direction = direction.normalize()
                speed = 80.0
                if dist < 120.0:
                    speed = 150.0
                rb.velocity.x = rb.velocity.x + (direction.x * speed - rb.velocity.x) * dt * 3.0
                rb.velocity.y = rb.velocity.y + (direction.y * speed - rb.velocity.y) * dt * 3.0
