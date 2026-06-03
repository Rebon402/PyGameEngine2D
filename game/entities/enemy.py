import math
import random

import pygame

from engine.ecs.components import AnimatedSprite, Collider, ParticleEmitter, RigidBody, Sprite, Transform
from engine.ecs.entity import Entity
from engine.ecs.script import Script
from engine.math.vec2 import Vec2
from engine.ai.steering import Steering
from game.scripts.enemy_script import EnemyScript

__all__ = ["create_enemy"]


def create_enemy(x: float, y: float, target: Entity) -> Entity:
    entity = Entity("enemy")
    entity.tag = "enemy"
    transform = entity.transform
    transform.position = Vec2(x, y)
    transform.scale = Vec2(2.0, 2.0)
    sprite = Sprite()
    sprite.surface = pygame.Surface((32, 32))
    sprite.surface.fill((220, 80, 60))
    sprite.visible = True
    entity.add_component(sprite)
    anim_sprite = AnimatedSprite()
    entity.add_component(anim_sprite)
    rb = RigidBody()
    rb.mass = 1.0
    rb.max_speed = 120.0
    rb.drag = 0.95
    rb.use_gravity = True
    entity.add_component(rb)
    collider = Collider()
    collider.shape = "aabb"
    collider.size = Vec2(26.0, 26.0)
    collider.layer = 2
    collider.mask = 0xFFFFFFFF | 0x00000001
    collider.friction = 0.4
    entity.add_component(collider)
    emitter = ParticleEmitter()
    emitter.emit_rate = 8.0
    emitter.lifetime_min = 0.3
    emitter.lifetime_max = 0.6
    emitter.speed_min = 5.0
    emitter.speed_max = 15.0
    emitter.size_start = 3.0
    emitter.size_end = 0.5
    emitter.color_start = (255, 120, 80, 150)
    emitter.color_end = (200, 50, 30, 0)
    entity.add_component(emitter)
    entity.add_script(EnemyScript())
    script = entity.get_script(EnemyScript)
    if script:
        script._target = target
    return entity
