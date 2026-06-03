import pygame

from engine.ecs.components import AnimatedSprite, Collider, ParticleEmitter, RigidBody, Sprite, Transform
from engine.ecs.entity import Entity
from engine.ecs.script import Script
from engine.math.vec2 import Vec2
from game.scripts.collectible_script import CollectibleScript

__all__ = ["create_collectible"]


def create_collectible(x: float, y: float, value: int = 10) -> Entity:
    entity = Entity("collectible")
    entity.tag = "collectible"
    transform = entity.transform
    transform.position = Vec2(x, y)
    sprite = Sprite()
    sprite.surface = pygame.Surface((20, 20))
    sprite.surface.fill((255, 215, 0))
    sprite.visible = True
    entity.add_component(sprite)
    sprite.offset = Vec2(10.0, 10.0)
    collider = Collider()
    collider.shape = "circle"
    collider.radius = 12.0
    collider.is_trigger = True
    collider.layer = 8
    collider.mask = 0x00000001
    entity.add_component(collider)
    anim = AnimatedSprite()
    rotate_frames = []
    for i in range(8):
        frame = pygame.Surface((20, 20))
        color = (255, 180 + i * 10, 0)
        frame.fill(f"#{color[0]:02x}{color[1]:02x}{color[2]:02x}")
        rotate_frames.append(frame)
    anim.add_animation("spin", rotate_frames, 0.08)
    anim.loop = True
    entity.add_component(anim)
    entity.add_script(CollectibleScript())
    script = entity.get_script(CollectibleScript)
    if script:
        script._value = value
    return entity
