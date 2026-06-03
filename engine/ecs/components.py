import math
import pygame

from engine.math.vec2 import Vec2

__all__ = [
    "Transform",
    "Sprite",
    "AnimatedSprite",
    "Camera",
    "Collider",
    "RigidBody",
    "ParticleEmitter",
]


class Transform:
    __slots__ = ("position", "scale", "_rotation", "_cos", "_sin", "enabled")

    def __init__(self) -> None:
        self.position = Vec2()
        self.scale = Vec2(1.0, 1.0)
        self._rotation = 0.0
        self._cos = 1.0
        self._sin = 0.0
        self.enabled = True

    @property
    def rotation(self) -> float:
        return self._rotation

    @rotation.setter
    def rotation(self, value: float) -> None:
        self._rotation = value
        self._cos = math.cos(value)
        self._sin = math.sin(value)

    @property
    def rotation_deg(self) -> float:
        return math.degrees(self._rotation)

    @rotation_deg.setter
    def rotation_deg(self, value: float) -> None:
        self.rotation = math.radians(value)

    def translate(self, v) -> None:
        self.position.x += v.x
        self.position.y += v.y

    def world_matrix(self) -> object:
        from engine.math.mat3 import Mat3
        return Mat3.translation(self.position.x, self.position.y) * Mat3.rotation(self._rotation) * Mat3.scaling(self.scale.x, self.scale.y)

    def transform_point(self, p) -> object:
        x = p.x
        y = p.y
        sx = self.scale.x
        sy = self.scale.y
        rx = x * self._cos - y * self._sin
        ry = x * self._sin + y * self._cos
        return Vec2(rx * sx + self.position.x, ry * sy + self.position.y)


class Sprite:
    __slots__ = ("surface", "offset", "layer", "color", "alpha", "flip_x", "flip_y", "visible", "enabled")

    def __init__(self) -> None:
        self.surface = None
        self.offset = Vec2()
        self.layer = 0
        self.color = (255, 255, 255)
        self.alpha = 255
        self.flip_x = False
        self.flip_y = False
        self.visible = True


class AnimatedSprite:
    __slots__ = (
        "_animations",
        "_current_anim",
        "frames",
        "frame_duration",
        "_current_frame",
        "_timer",
        "loop",
        "playing",
        "layer",
        "flip_x",
        "flip_y",
        "visible",
        "enabled",
    )

    def __init__(self) -> None:
        self._animations = {}
        self._current_anim = ""
        self.frames = []
        self.frame_duration = 0.1
        self._current_frame = 0
        self._timer = 0.0
        self.loop = True
        self.playing = True
        self.layer = 0
        self.flip_x = False
        self.flip_y = False
        self.visible = True

    def update(self, dt: float) -> None:
        if not self.playing or not self.frames:
            return
        self._timer += dt
        if self._timer >= self.frame_duration:
            self._timer -= self.frame_duration
            self._current_frame += 1
            frame_count = len(self.frames)
            if self._current_frame >= frame_count:
                if self.loop:
                    self._current_frame = 0
                else:
                    self._current_frame = frame_count - 1
                    self.playing = False

    def play_animation(self, name: str, reset: bool = True) -> None:
        if name == self._current_anim and not reset:
            return
        anim = self._animations.get(name)
        if not anim:
            return
        self._current_anim = name
        self.frames = anim
        self.frame_duration = 0.1
        self._current_frame = 0
        self._timer = 0.0
        self.playing = True

    def add_animation(self, name: str, frames: list, duration: float = 0.1) -> None:
        self._animations[name] = frames
        if not self._current_anim:
            self.play_animation(name)

    @property
    def current_surface(self):
        if self.frames:
            return self.frames[self._current_frame]
        return pygame.Surface((1, 1))

    def play(self) -> None:
        self.playing = True

    def pause(self) -> None:
        self.playing = False

    def reset(self) -> None:
        self._current_frame = 0
        self._timer = 0.0
        self.playing = True

    @property
    def current_animation(self) -> str:
        return self._current_anim


class Camera:
    __slots__ = (
        "position",
        "zoom",
        "rotation",
        "viewport",
        "bounds",
        "shake_intensity",
        "_shake_timer",
        "_shake_duration",
        "_shake_offset",
        "target",
        "follow_speed",
        "look_ahead",
        "enabled",
    )

    def __init__(self) -> None:
        self.position = Vec2()
        self.zoom = 1.0
        self.rotation = 0.0
        self.viewport = (0, 0, 1, 1)
        self.bounds = None
        self.shake_intensity = 0.0
        self._shake_timer = 0.0
        self._shake_duration = 0.0
        self._shake_offset = Vec2()
        self.target = None
        self.follow_speed = 0.0
        self.look_ahead = Vec2()
        self.enabled = True

    def world_to_screen(self, world_pos, screen_size: tuple) -> object:
        sx, sy, sw, sh = self.viewport
        rel = world_pos - self.position
        scaled = rel * self.zoom
        center_x = sw / 2.0 + scaled.x + self._shake_offset.x
        center_y = sh / 2.0 + scaled.y + self._shake_offset.y
        return Vec2(sx + center_x, sy + center_y)

    def screen_to_world(self, screen_pos, screen_size: tuple) -> object:
        sx, sy, sw, sh = self.viewport
        center_x = screen_pos.x - sx - sw / 2.0 - self._shake_offset.x
        center_y = screen_pos.y - sy - sh / 2.0 - self._shake_offset.y
        rel = Vec2(center_x, center_y) / self.zoom
        return rel + self.position

    def shake(self, intensity: float, duration: float) -> None:
        self.shake_intensity = intensity
        self._shake_duration = duration
        self._shake_timer = 0.0

    def update(self, dt: float) -> None:
        import random as _rnd
        if self._shake_duration > 0.0:
            self._shake_timer += dt
            if self._shake_timer >= self._shake_duration:
                self._shake_duration = 0.0
                self.shake_intensity = 0.0
                self._shake_offset = Vec2()
            else:
                progress = self._shake_timer / self._shake_duration
                decay = max(0.0, 1.0 - progress)
                amp = self.shake_intensity * decay
                self._shake_offset = Vec2((_rnd.random() - 0.5) * amp * 2.0, (_rnd.random() - 0.5) * amp * 2.0)
        if self.target is not None:
            target_pos = self.target.transform.position + self.look_ahead
            if self.follow_speed <= 0.0:
                self.position = target_pos
            else:
                step = min(self.follow_speed * dt * 60.0, 1.0)
                self.position.x += (target_pos.x - self.position.x) * step
                self.position.y += (target_pos.y - self.position.y) * step

    def get_view_rect(self, screen_size: tuple) -> pygame.FRect:
        _, _, sw, sh = self.viewport
        half_w = sw / (2.0 * self.zoom)
        half_h = sh / (2.0 * self.zoom)
        return pygame.FRect(self.position.x - half_w, self.position.y - half_h, half_w * 2, half_h * 2)


class Collider:
    __slots__ = ("shape", "offset", "size", "radius", "is_trigger", "layer", "mask", "friction", "restitution", "enabled")

    def __init__(self) -> None:
        self.shape = "aabb"
        self.offset = Vec2()
        self.size = Vec2(32.0, 32.0)
        self.radius = 16.0
        self.is_trigger = False
        self.layer = 0
        self.mask = 0xFFFFFFFF
        self.friction = 0.5
        self.restitution = 0.0
        self.enabled = True

    def get_world_rect(self, transform) -> pygame.FRect:
        cx = transform.position.x + self.offset.x
        cy = transform.position.y + self.offset.y
        return pygame.FRect(cx - self.size.x / 2.0, cy - self.size.y / 2.0, self.size.x, self.size.y)

    def get_world_center(self, transform) -> object:
        return transform.position + self.offset


class RigidBody:
    __slots__ = (
        "velocity",
        "acceleration",
        "_mass",
        "inv_mass",
        "drag",
        "angular_velocity",
        "angular_drag",
        "use_gravity",
        "is_kinematic",
        "gravity_scale",
        "max_speed",
        "enabled",
    )

    def __init__(self) -> None:
        self.velocity = Vec2()
        self.acceleration = Vec2()
        self._mass = 1.0
        self.inv_mass = 1.0
        self.drag = 0.0
        self.angular_velocity = 0.0
        self.angular_drag = 0.0
        self.use_gravity = True
        self.is_kinematic = False
        self.gravity_scale = 1.0
        self.max_speed = 0.0
        self.enabled = True

    @property
    def mass(self) -> float:
        return self._mass

    @mass.setter
    def mass(self, value: float) -> None:
        self._mass = value
        if value <= 0.0:
            self.inv_mass = 0.0
        else:
            self.inv_mass = 1.0 / value

    def apply_force(self, f) -> None:
        self.velocity.x += f.x * self.inv_mass
        self.velocity.y += f.y * self.inv_mass

    def apply_impulse(self, imp) -> None:
        self.velocity.x += imp.x * self.inv_mass
        self.velocity.y += imp.y * self.inv_mass

    def apply_force_at_point(self, f, point, pivot) -> None:
        rx = point.x - pivot.x
        ry = point.y - pivot.y
        torque = rx * f.y - ry * f.x
        self.apply_force(f)
        self.angular_velocity += torque / max(self._mass, 1e-6)


class ParticleEmitter:
    __slots__ = (
        "_pool",
        "particles",
        "emit_rate",
        "_emit_timer",
        "burst_count",
        "lifetime_min",
        "lifetime_max",
        "speed_min",
        "speed_max",
        "size_start",
        "size_end",
        "color_start",
        "color_end",
        "gravity_scale",
        "direction",
        "spread_angle",
        "max_particles",
        "playing",
        "world_space",
        "enabled",
    )

    def __init__(self) -> None:
        self._pool = []
        self.particles = []
        self.emit_rate = 10.0
        self._emit_timer = 0.0
        self.burst_count = 0
        self.lifetime_min = 0.5
        self.lifetime_max = 1.0
        self.speed_min = 50.0
        self.speed_max = 100.0
        self.size_start = 8.0
        self.size_end = 2.0
        self.color_start = (255, 255, 255, 255)
        self.color_end = (255, 255, 255, 0)
        self.gravity_scale = 1.0
        self.direction = 0.0
        self.spread_angle = math.pi * 2.0
        self.max_particles = 256
        self.playing = True
        self.world_space = True
        self.enabled = True

    def _get_particle(self) -> dict:
        if self._pool:
            p = self._pool.pop()
            p["pos"] = Vec2()
            p["vel"] = Vec2()
            p["life"] = 0.0
            p["max_life"] = 0.0
            p["size"] = 0.0
            p["color"] = (0, 0, 0, 0)
            p["alpha"] = 255
            return p
        return {
            "pos": Vec2(),
            "vel": Vec2(),
            "life": 0.0,
            "max_life": 0.0,
            "size": 0.0,
            "color": (0, 0, 0, 0),
            "alpha": 255,
        }

    def _release_particle(self, p) -> None:
        if len(self._pool) < self.max_particles:
            self._pool.append(p)

    def update(self, dt: float, world_pos, gravity) -> None:
        import random as _rnd
        if self.playing:
            self._emit_timer += dt
            interval = 1.0 / self.emit_rate if self.emit_rate > 0.0 else 0.0
            while self._emit_timer >= interval and len(self.particles) < self.max_particles:
                self._emit_timer -= interval
                p = self._get_particle()
                angle = self.direction + (_rnd.random() - 0.5) * self.spread_angle
                speed = self.speed_min + _rnd.random() * (self.speed_max - self.speed_min)
                p["vel"] = Vec2(math.cos(angle), math.sin(angle)) * speed
                p["life"] = self.lifetime_min + _rnd.random() * (self.lifetime_max - self.lifetime_min)
                p["max_life"] = p["life"]
                p["size"] = self.size_start
                p["color"] = self.color_start
                p["alpha"] = self.color_start[3] if len(self.color_start) > 3 else 255
                if self.world_space:
                    p["pos"] = world_pos.copy()
                else:
                    p["pos"] = Vec2()
                self.particles.append(p)
        alive = []
        for p in self.particles:
            p["vel"].x += gravity.x * self.gravity_scale * dt
            p["vel"].y += gravity.y * self.gravity_scale * dt
            p["pos"].x += p["vel"].x * dt
            p["pos"].y += p["vel"].y * dt
            p["life"] -= dt
            if p["life"] <= 0.0:
                self._release_particle(p)
            else:
                alive.append(p)
        self.particles = alive

    def burst(self, count: int, world_pos) -> None:
        import random as _rnd
        for _ in range(count):
            if len(self.particles) >= self.max_particles:
                break
            p = self._get_particle()
            angle = self.direction + (_rnd.random() - 0.5) * self.spread_angle
            speed = self.speed_min + _rnd.random() * (self.speed_max - self.speed_min)
            p["vel"] = Vec2(math.cos(angle), math.sin(angle)) * speed
            p["life"] = self.lifetime_min + _rnd.random() * (self.lifetime_max - self.lifetime_min)
            p["max_life"] = p["life"]
            p["size"] = self.size_start
            p["color"] = self.color_start
            p["alpha"] = self.color_start[3] if len(self.color_start) > 3 else 255
            p["pos"] = world_pos.copy()
            self.particles.append(p)

    def draw(self, surface: pygame.Surface, camera, screen_size: tuple) -> None:
        for p in self.particles:
            try:
                screen_pos = camera.world_to_screen(p["pos"], screen_size)
                radius = max(1, int(p["size"] * camera.zoom))
                color = (p["color"][0], p["color"][1], p["color"][2], p["alpha"])
                s = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(s, color, (radius, radius), radius)
                surface.blit(s, (int(screen_pos.x - radius), int(screen_pos.y - radius)))
            except Exception:
                pass