import math

import pygame

from engine.math.vec2 import Vec2
from engine.math.rect_utils import frect_overlap

__all__ = ["CollisionInfo", "RaycastHit", "CollisionSolver"]


class CollisionInfo:
    __slots__ = ("entity_a", "entity_b", "normal", "penetration", "contact_point", "is_trigger")

    def __init__(self) -> None:
        self.entity_a = None
        self.entity_b = None
        self.normal = Vec2()
        self.penetration = 0.0
        self.contact_point = Vec2()
        self.is_trigger = False


class RaycastHit:
    __slots__ = ("entity", "point", "normal", "distance")

    def __init__(self) -> None:
        self.entity = None
        self.point = Vec2()
        self.normal = Vec2()
        self.distance = 0.0


class CollisionSolver:
    __slots__ = ()

    @staticmethod
    def resolve_aabb(ea, eb, ra: pygame.FRect, rb: pygame.FRect) -> CollisionInfo | None:
        if not frect_overlap(ra, rb):
            return None
        info = CollisionInfo()
        info.entity_a = ea
        info.entity_b = eb
        dx = (ra.centerx - rb.centerx) / (ra.width + rb.width) * 2.0
        dy = (ra.centery - rb.centery) / (ra.height + rb.height) * 2.0
        if abs(dx) < abs(dy):
            info.normal = Vec2(-1.0 if dx < 0.0 else 1.0, 0.0)
            info.penetration = min(ra.right - rb.left, rb.right - ra.left)
            info.contact_point = Vec2(
                (ra.centerx if dx < 0.0 else rb.centerx) + info.normal.x * (ra.width if dx < 0.0 else rb.width) / 2.0,
                (ra.centery + rb.centery) / 2.0,
            )
        else:
            info.normal = Vec2(0.0, -1.0 if dy < 0.0 else 1.0)
            info.penetration = min(ra.bottom - rb.top, rb.bottom - ra.top)
            info.contact_point = Vec2(
                (ra.centerx + rb.centerx) / 2.0,
                (ra.centery if dy < 0.0 else rb.centery) + info.normal.y * (ra.height if dy < 0.0 else rb.height) / 2.0,
            )
        return info

    @staticmethod
    def resolve_circles(ea, eb, ca: Vec2, cb: Vec2, ra: float, rb: float) -> CollisionInfo | None:
        diff = cb - ca
        dist_sq = diff.x * diff.x + diff.y * diff.y
        radius_sum = ra + rb
        if dist_sq >= radius_sum * radius_sum:
            return None
        info = CollisionInfo()
        info.entity_a = ea
        info.entity_b = eb
        dist = math.sqrt(dist_sq)
        if dist == 0.0:
            info.normal = Vec2(1.0, 0.0)
            info.penetration = ra
        else:
            info.normal = Vec2(diff.x / dist, diff.y / dist)
            info.penetration = radius_sum - dist
        info.contact_point = ca + info.normal * ra
        return info

    @staticmethod
    def resolve_aabb_circle(ea, eb, rect: pygame.FRect, center: Vec2, radius: float) -> CollisionInfo | None:
        closest_x = max(rect.x, min(center.x, rect.x + rect.w))
        closest_y = max(rect.y, min(center.y, rect.y + rect.h))
        dx = center.x - closest_x
        dy = center.y - closest_y
        dist_sq = dx * dx + dy * dy
        if dist_sq >= radius * radius:
            return None
        info = CollisionInfo()
        info.entity_a = ea
        info.entity_b = eb
        dist = math.sqrt(dist_sq)
        if dist == 0.0:
            cx = rect.x + rect.w / 2.0
            cy = rect.y + rect.h / 2.0
            dx_rect = center.x - cx
            dy_rect = center.y - cy
            hw = rect.w / 2.0
            hh = rect.h / 2.0
            nx = dx_rect / hw if hw > 0 else 0.0
            ny = dy_rect / hh if hh > 0 else 0.0
            info.normal = Vec2(nx, ny).normalize()
            info.penetration = radius
        else:
            info.normal = Vec2(dx / dist, dy / dist)
            info.penetration = radius - dist
        info.contact_point = Vec2(closest_x, closest_y)
        return info

    @staticmethod
    def apply_positional_correction(ea, eb, info: CollisionInfo, correction: float = 0.8) -> None:
        from engine.ecs.components import RigidBody

        if not info.is_trigger:
            percent = correction / 2.0
            slop = 0.1
            total_inv_mass = ea.transform if hasattr(ea, "transform") else 1
            if hasattr(ea, "get_component"):
                rb_a = ea.get_component(RigidBody)
                rb_b = eb.get_component(RigidBody)
                inv_a = rb_a.inv_mass if rb_a and rb_a.enabled else 0.0
                inv_b = rb_b.inv_mass if rb_b and rb_b.enabled else 0.0
                total_inv = inv_a + inv_b
                if total_inv == 0.0:
                    return
                corr = max(info.penetration - slop, 0.0) / total_inv * percent
                if rb_a and not rb_a.is_kinematic and inv_a > 0.0:
                    ea.transform.position -= info.normal * corr * inv_a
                if rb_b and not rb_b.is_kinematic and inv_b > 0.0:
                    eb.transform.position += info.normal * corr * inv_b
            else:
                slop = 0.01
                corr = max(info.penetration - slop, 0.0) * percent
                if hasattr(ea, "transform"):
                    ea.transform.position -= info.normal * corr
                if hasattr(eb, "transform"):
                    eb.transform.position += info.normal * corr

    @staticmethod
    def apply_velocity_response(ea, eb, info: CollisionInfo) -> None:
        from engine.ecs.components import Collider, RigidBody

        rb_a = ea.get_component(RigidBody) if hasattr(ea, "get_component") else None
        rb_b = eb.get_component(RigidBody) if hasattr(eb, "get_component") else None
        if not rb_a or not rb_b:
            return
        rel_vel = rb_a.velocity - rb_b.velocity
        vel_along_normal = rel_vel.x * info.normal.x + rel_vel.y * info.normal.y
        if vel_along_normal > 0:
            return
        inv_a = rb_a.inv_mass
        inv_b = rb_b.inv_mass
        total_inv = inv_a + inv_b
        if total_inv == 0.0:
            return
        ca = ea.get_component(Collider) if hasattr(ea, "get_component") else None
        cb = eb.get_component(Collider) if hasattr(eb, "get_component") else None
        ea_rest = ca.restitution if ca else 0.0
        eb_rest = cb.restitution if cb else 0.0
        e = min(ea_rest, eb_rest)
        j = -(1.0 + e) * vel_along_normal / total_inv
        impulse = Vec2(info.normal.x * j, info.normal.y * j)
        if not rb_a.is_kinematic:
            rb_a.velocity.x += impulse.x * inv_a
            rb_a.velocity.y += impulse.y * inv_a
        if not rb_b.is_kinematic:
            rb_b.velocity.x -= impulse.x * inv_b
            rb_b.velocity.y -= impulse.y * inv_b
