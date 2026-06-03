import math

from engine.ecs.components import AnimatedSprite, Collider, ParticleEmitter, RigidBody, Sprite, Transform
from engine.ecs.script import Script
from engine.math.vec2 import Vec2

__all__ = ["PlayerScript"]


class PlayerScript(Script):
    __slots__ = ()

    def on_update(self, dt: float) -> None:
        if not self._entity:
            return
        rb = self._entity.get_component(RigidBody)
        if rb:
            speed = 250.0
            engine = self._engine
            if engine and engine._input.action_held("move_right"):
                rb.acceleration.x += speed
            if engine and engine._input.action_held("move_left"):
                rb.acceleration.x -= speed
            if engine and engine._input.action_held("move_down"):
                rb.acceleration.y += speed
            if engine and engine._input.action_held("move_up"):
                rb.acceleration.y -= speed
            drag = 0.88
            rb.velocity.x *= drag
            rb.velocity.y *= drag
