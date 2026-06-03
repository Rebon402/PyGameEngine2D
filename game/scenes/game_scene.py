import pygame

from engine.ecs.components import AnimatedSprite, Camera, Collider, RigidBody, Sprite, Transform
from engine.ecs.entity import Entity
from engine.ecs.script import Script
from engine.math.vec2 import Vec2
from engine.scene.scene import Scene
from engine.systems.camera_system import CameraSystem
from engine.systems.physics import PhysicsWorld
from engine.systems.renderer import Camera as CameraComponent, Renderer
from engine.ui.canvas import Canvas
from engine.ui.label import Label
from engine.utils.events import EventBus
from engine.utils.timer import Timer

from game.scripts.player_script import PlayerScript
from game.entities.player import create_player


class GameScene(Scene):
    def __init__(self) -> None:
        super().__init__("game")
        self._player = None
        self._ui_canvas = None
        self._score_label = None

    def on_enter(self) -> None:
        self._create_world()
        if self._engine:
            self._engine._camera.viewport = (0, 0, self._engine._config.width, self._engine._config.height)
            self._engine._camera.bounds = (0.0, 0.0, 800.0, 600.0)
            self._engine._camera.follow_speed = 3.0
            self._engine._camera.target = self._player

    def _create_world(self) -> None:
        self._player = create_player()
        self.add_entity(self._player)
        ground = Entity("ground")
        ground.tag = "ground"
        ground.transform.position = Vec2(400.0, 520.0)
        ground_sprite = Sprite()
        ground_sprite.surface = pygame.Surface((800, 40))
        ground_sprite.surface.fill((80, 200, 80))
        ground.add_component(ground_sprite)
        ground_rb = RigidBody()
        ground_rb.mass = 0.0
        ground_rb.is_kinematic = True
        ground_rb.use_gravity = False
        ground.add_component(ground_rb)
        ground_collider = Collider()
        ground_collider.shape = "aabb"
        ground_collider.size = Vec2(800.0, 40.0)
        ground_collider.offset = Vec2(0.0, 0.0)
        ground.add_component(ground_collider)
        self.add_entity(ground)
        wall_left = Entity("wall_left")
        wall_left.tag = "wall"
        wall_left.transform.position = Vec2(-20.0, 300.0)
        wall_sprite = Sprite()
        wall_sprite.surface = pygame.Surface((40, 600))
        wall_sprite.surface.fill((120, 120, 120))
        wall_left.add_component(wall_sprite)
        wall_rb = RigidBody()
        wall_rb.mass = 0.0
        wall_rb.is_kinematic = True
        wall_rb.use_gravity = False
        wall_left.add_component(wall_rb)
        wall_collider = Collider()
        wall_collider.shape = "aabb"
        wall_collider.size = Vec2(40.0, 600.0)
        wall_collider.offset = Vec2(0.0, 0.0)
        wall_left.add_component(wall_collider)
        self.add_entity(wall_left)
        wall_right = Entity("wall_right")
        wall_right.tag = "wall"
        wall_right.transform.position = Vec2(820.0, 300.0)
        wall_sprite_r = Sprite()
        wall_sprite_r.surface = pygame.Surface((40, 600))
        wall_sprite_r.surface.fill((120, 120, 120))
        wall_right.add_component(wall_sprite_r)
        wall_rb_r = RigidBody()
        wall_rb_r.mass = 0.0
        wall_rb_r.is_kinematic = True
        wall_rb_r.use_gravity = False
        wall_right.add_component(wall_rb_r)
        wall_collider_r = Collider()
        wall_collider_r.shape = "aabb"
        wall_collider_r.size = Vec2(40.0, 600.0)
        wall_collider_r.offset = Vec2(0.0, 0.0)
        wall_right.add_component(wall_collider_r)
        self.add_entity(wall_right)

    def on_update(self, dt: float) -> None:
        super().on_update(dt)
        if self._player:
            rb = self._player.get_component(RigidBody)
            if rb and self._engine:
                speed = 400.0
                if self._engine._input.action_held("move_right"):
                    rb.acceleration.x += speed
                if self._engine._input.action_held("move_left"):
                    rb.acceleration.x -= speed
                if self._engine._input.action_held("jump") and abs(rb.velocity.y) < 10.0:
                    rb.velocity.y = -350.0
                drag = 0.85
                rb.velocity.x *= drag

    def on_draw(self, renderer) -> None:
        for entity in self._entities:
            if not entity.active:
                continue
            sprite = entity.get_component(Sprite)
            if sprite and sprite.surface and sprite.visible:
                renderer.submit(sprite.surface, entity.transform.position, layer=sprite.layer, flip_x=sprite.flip_x, flip_y=sprite.flip_y, alpha=sprite.alpha)
