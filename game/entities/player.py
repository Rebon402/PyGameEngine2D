import math

import pygame

from engine.ecs.components import AnimatedSprite, Collider, ParticleEmitter, RigidBody, Sprite
from engine.ecs.entity import Entity
from engine.math.vec2 import Vec2

__all__ = ["create_player"]


def create_player() -> Entity:
    entity = Entity("player")
    entity.tag = "player"
    transform = entity.transform
    transform.position = Vec2(400.0, 300.0)
    transform.scale = Vec2(2.0, 2.0)
    sprite = Sprite()
    sprite.surface = pygame.Surface((32, 32))
    sprite.surface.fill((70, 130, 255))
    sprite.visible = True
    entity.add_component(sprite)
    anim_sprite = AnimatedSprite()
    entity.add_component(anim_sprite)
    frames = []
    for i in range(4):
        frame = pygame.Surface((32, 32))
        shade = 70 + i * 20
        frame.fill((70, shade, 255))
        frames.append(frame)
    anim_sprite.add_animation("idle", frames, 0.15)
    anim_sprite.play_animation("idle")
    rb = RigidBody()
    rb.mass = 1.0
    rb.max_speed = 300.0
    rb.use_gravity = True
    rb.gravity_scale = 1.0
    entity.add_component(rb)
    collider = Collider()
    collider.shape = "aabb"
    collider.size = Vec2(28.0, 28.0)
    collider.layer = 1
    collider.mask = 0xFFFFFFFF
    collider.friction = 0.4
    entity.add_component(collider)
    emitter = ParticleEmitter()
    emitter.emit_rate = 20.0
    emitter.lifetime_min = 0.2
    emitter.lifetime_max = 0.5
    emitter.speed_min = 10.0
    emitter.speed_max = 30.0
    emitter.size_start = 4.0
    emitter.size_end = 0.0
    emitter.color_start = (100, 180, 255, 200)
    emitter.color_end = (50, 80, 200, 0)
    emitter.direction = math.pi / 2.0
    emitter.spread_angle = math.pi
    entity.add_component(emitter)
    return entity
