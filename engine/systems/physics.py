import math

import pygame

try:
    import pymunk
    _PYMUNK = True
except ImportError:
    _PYMUNK = False

from engine.ecs.components import Collider, RigidBody
from engine.math.vec2 import Vec2
from engine.systems.collision import CollisionInfo, CollisionSolver, RaycastHit
from engine.systems.spatial_hash import SpatialHash

__all__ = ["PhysicsWorld"]


class PhysicsWorld:
    __slots__ = (
        "gravity",
        "substeps",
        "_spatial_hash",
        "_collisions",
        "_triggers",
        "_pym_space",
        "_pym_bodies",
        "_pym_shapes",
        "_use_pymunk",
        "_entities",
    )

    def __init__(self, gravity: Vec2, substeps: int = 2, use_pymunk: bool = False, pymunk_iterations: int = 10) -> None:
        self.gravity = gravity
        self.substeps = substeps
        self._spatial_hash = SpatialHash(64.0)
        self._collisions: list[CollisionInfo] = []
        self._triggers: list[CollisionInfo] = []
        self._pym_space = None
        self._pym_bodies: dict[int, pymunk.Body] = {}
        self._pym_shapes: dict[int, pymunk.Shape] = {}
        self._use_pymunk = False
        self._entities: list = []
        if _PYMUNK and use_pymunk:
            self._pym_space = pymunk.Space()
            self._pym_space.gravity = (gravity.x, gravity.y)
            self._pym_space.iterations = pymunk_iterations
            self._use_pymunk = True

    def update(self, entities: list, dt: float) -> None:
        self._entities = entities
        self._collisions = []
        self._triggers = []
        if self._use_pymunk:
            self._update_pymunk(entities, dt)
        else:
            self._update_builtin(entities, dt)

    def _update_builtin(self, entities: list, dt: float) -> None:
        sub_dt = dt / self.substeps
        for _ in range(self.substeps):
            for entity in entities:
                if not entity.active:
                    continue
                rb = entity.get_component(RigidBody)
                if not rb or not rb.enabled or rb.is_kinematic:
                    continue
                if rb.use_gravity:
                    rb.velocity = rb.velocity + self.gravity * rb.gravity_scale * sub_dt
                rb.velocity = rb.velocity + rb.acceleration * sub_dt
                drag_factor = 1.0 - rb.drag * sub_dt
                if drag_factor < 0.0:
                    drag_factor = 0.0
                rb.velocity.x = rb.velocity.x * drag_factor
                rb.velocity.y = rb.velocity.y * drag_factor
                if rb.max_speed > 0.0:
                    speed_sq = rb.velocity.x * rb.velocity.x + rb.velocity.y * rb.velocity.y
                    max_sq = rb.max_speed * rb.max_speed
                    if speed_sq > max_sq:
                        inv_len = rb.max_speed / math.sqrt(speed_sq)
                        rb.velocity.x = rb.velocity.x * inv_len
                        rb.velocity.y = rb.velocity.y * inv_len
                entity.transform.position = entity.transform.position + rb.velocity * sub_dt
                entity.transform.rotation = entity.transform.rotation + rb.angular_velocity * sub_dt
                rb.acceleration = Vec2()
            spatial = self._spatial_hash
            spatial.clear()
            spatial.rebuild(entities)
            cells = spatial._cells
            processed: set = set()
            for entity in entities:
                if not entity.active:
                    continue
                collider = entity.get_component(Collider)
                if not collider or not collider.enabled:
                    continue
                rect = collider.get_world_rect(entity.transform)
                candidates = spatial.query(rect)
                for other in candidates:
                    if other.id <= entity.id or other.id in processed:
                        continue
                    oc = other.get_component(Collider)
                    if not oc or not oc.enabled:
                        continue
                    info = self._resolve_pair(entity, other)
                    if info:
                        if info.entity_a.get_component(Collider).is_trigger or info.entity_b.get_component(Collider).is_trigger:
                            self._triggers.append(info)
                        else:
                            self._collisions.append(info)
                            CollisionSolver.apply_positional_correction(entity, other, info)
                            CollisionSolver.apply_velocity_response(entity, other, info)
            for entity in entities:
                processed.add(entity.id)

    def _resolve_pair(self, ea, eb) -> CollisionInfo | None:
        ca = ea.get_component(Collider)
        cb = eb.get_component(Collider)
        if ca.shape == "circle" and cb.shape == "circle":
            center_a = ca.get_world_center(ea.transform)
            center_b = cb.get_world_center(eb.transform)
            return CollisionSolver.resolve_circles(ea, eb, center_a, center_b, ca.radius, cb.radius)
        ra = ca.get_world_rect(ea.transform)
        rb = cb.get_world_rect(eb.transform)
        if ca.shape == "aabb" and cb.shape == "aabb":
            return CollisionSolver.resolve_aabb(ea, eb, ra, rb)
        if ca.shape == "circle" and cb.shape == "aabb":
            center = ca.get_world_center(ea.transform)
            return CollisionSolver.resolve_aabb_circle(ea, eb, rb, center, ca.radius)
        if ca.shape == "aabb" and cb.shape == "circle":
            center = cb.get_world_center(eb.transform)
            res = CollisionSolver.resolve_aabb_circle(eb, ea, ra, center, cb.radius)
            if res:
                res.entity_a = ea
                res.entity_b = eb
                res.normal = Vec2(-res.normal.x, -res.normal.y)
            return res
        return None

    def _update_pymunk(self, entities: list, dt: float) -> None:
        if not self._pym_space:
            return
        self._pym_bodies.clear()
        self._pym_shapes.clear()
        for entity in entities:
            if not entity.active:
                continue
            rb = entity.get_component(RigidBody)
            collider = entity.get_component(Collider)
            if not rb or not collider or not collider.enabled:
                continue
            body_type = pymunk.Body.STATIC if rb.is_kinematic else pymunk.Body.DYNAMIC
            mass = 0.0 if rb.is_kinematic else max(rb.mass, 1e-6)
            if collider.shape == "circle":
                moment = pymunk.moment_for_circle(mass, 0, collider.radius)
            else:
                moment = pymunk.moment_for_box(mass, (collider.size.x, collider.size.y))
            body = pymunk.Body(mass, moment, body_type=body_type)
            body.position = (entity.transform.position.x, entity.transform.position.y)
            body.angle = entity.transform.rotation
            if collider.shape == "circle":
                shape = pymunk.Circle(body, collider.radius)
            else:
                shape = pymunk.Poly.create_box(body, (collider.size.x, collider.size.y))
            shape.friction = collider.friction
            shape.restitution = collider.restitution
            shape.collision_type = collider.layer
            self._pym_space.add(body, shape)
            self._pym_bodies[entity.id] = body
            self._pym_shapes[entity.id] = shape
        self._pym_space.step(dt)
        for entity in entities:
            if not entity.active:
                continue
            body = self._pym_bodies.get(entity.id)
            if not body:
                continue
            entity.transform.position = Vec2(body.position.x, body.position.y)
            entity.transform.rotation = body.angle
            rb = entity.get_component(RigidBody)
            if rb:
                rb.velocity = Vec2(body.velocity.x, body.velocity.y)

    def add_entity_to_pymunk(self, entity) -> None:
        if not self._use_pymunk or not self._pym_space:
            return
        rb = entity.get_component(RigidBody)
        collider = entity.get_component(Collider)
        if not rb or not collider:
            return
        body_type = pymunk.Body.STATIC if rb.is_kinematic else pymunk.Body.DYNAMIC
        mass = 0.0 if rb.is_kinematic else max(rb.mass, 1e-6)
        if collider.shape == "circle":
            moment = pymunk.moment_for_circle(mass, 0, collider.radius)
        else:
            moment = pymunk.moment_for_box(mass, (collider.size.x, collider.size.y))
        body = pymunk.Body(mass, moment, body_type=body_type)
        body.position = (entity.transform.position.x, entity.transform.position.y)
        body.angle = entity.transform.rotation
        if collider.shape == "circle":
            shape = pymunk.Circle(body, collider.radius)
        else:
            shape = pymunk.Poly.create_box(body, (collider.size.x, collider.size.y))
        shape.friction = collider.friction
        shape.restitution = collider.restitution
        shape.collision_type = collider.layer
        self._pym_space.add(body, shape)
        self._pym_bodies[entity.id] = body
        self._pym_shapes[entity.id] = shape

    def remove_entity_from_pymunk(self, entity_id: int) -> None:
        body = self._pym_bodies.pop(entity_id, None)
        shape = self._pym_shapes.pop(entity_id, None)
        if body and shape:
            try:
                self._pym_space.remove(body, shape)
            except Exception:
                pass

    def _sync_to_pymunk(self, entities: list) -> None:
        if not self._use_pymunk or not self._pym_space:
            return
        for entity in entities:
            body = self._pym_bodies.get(entity.id)
            if body and body.body_type == pymunk.Body.KINEMATIC:
                body.position = (entity.transform.position.x, entity.transform.position.y)
                body.angle = entity.transform.rotation

    def _sync_from_pymunk(self, entities: list) -> None:
        if not self._use_pymunk or not self._pym_space:
            return
        for entity in entities:
            body = self._pym_bodies.get(entity.id)
            if not body:
                continue
            entity.transform.position = Vec2(body.position.x, body.position.y)
            entity.transform.rotation = body.angle
            rb = entity.get_component(RigidBody)
            if rb:
                rb.velocity = Vec2(body.velocity.x, body.velocity.y)

    def raycast(self, origin: Vec2, direction: Vec2, max_dist: float, layer_mask: int = 0xFFFFFFFF) -> RaycastHit | None:
        length = direction.length()
        if length == 0.0:
            return None
        nx = direction.x / length
        ny = direction.y / length
        end = Vec2(origin.x + nx * max_dist, origin.y + ny * max_dist)
        spatial = self._spatial_hash
        min_dist = max_dist
        closest = None
        rect_query = pygame.FRect(
            min(origin.x, end.x) - 32.0,
            min(origin.y, end.y) - 32.0,
            abs(end.x - origin.x) + 64.0,
            abs(end.y - origin.y) + 64.0,
        )
        candidates = spatial.query(rect_query)
        for entity in candidates:
            collider = entity.get_component(Collider)
            if not collider or not collider.enabled:
                continue
            if (collider.layer & layer_mask) == 0:
                continue
            wrect = collider.get_world_rect(entity.transform)
            hit = self._ray_aabb(origin, end, wrect)
            if hit and hit["dist"] < min_dist:
                min_dist = hit["dist"]
                closest = hit
        if closest:
            res = RaycastHit()
            res.entity = closest.get("entity")
            res.point = closest["point"]
            res.normal = closest["normal"]
            res.distance = closest["dist"]
            return res
        return None

    def _ray_aabb(self, origin: Vec2, end: Vec2, rect: pygame.FRect) -> dict | None:
        inv_dx = 1.0 / (end.x - origin.x) if end.x != origin.x else float("inf")
        inv_dy = 1.0 / (end.y - origin.y) if end.y != origin.y else float("inf")
        t1 = (rect.x - origin.x) * inv_dx
        t2 = (rect.x + rect.w - origin.x) * inv_dx
        t3 = (rect.y - origin.y) * inv_dy
        t4 = (rect.y + rect.h - origin.y) * inv_dy
        tmin = max(min(t1, t2), min(t3, t4))
        tmax = min(max(t1, t2), max(t3, t4))
        if tmax < 0 or tmin > tmax or tmin > 1:
            return None
        t = max(tmin, 0.0)
        if t > 1:
            return None
        point = Vec2(origin.x + (end.x - origin.x) * t, origin.y + (end.y - origin.y) * t)
        normal = Vec2(0.0, 0.0)
        if t1 > t3 and t1 > t4:
            normal = Vec2(-1.0, 0.0)
        elif t2 > t3 and t2 > t4:
            normal = Vec2(1.0, 0.0)
        elif t3 > t1 and t3 > t2:
            normal = Vec2(0.0, -1.0)
        else:
            normal = Vec2(0.0, 1.0)
        dist = math.sqrt((end.x - origin.x) ** 2 + (end.y - origin.y) ** 2) * t
        return {"point": point, "normal": normal, "dist": dist}

    def get_collisions(self) -> list[CollisionInfo]:
        return list(self._collisions)

    def get_triggers(self) -> list[CollisionInfo]:
        return list(self._triggers)
