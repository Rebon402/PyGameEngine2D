import math

from engine.math.vec2 import Vec2

__all__ = ["_SteeringResult", "Steering"]


class _SteeringResult:
    __slots__ = ("linear", "angular")

    def __init__(self, linear: Vec2, angular: float = 0.0) -> None:
        self.linear = linear
        self.angular = angular


class Steering:
    __slots__ = ()

    @staticmethod
    def seek(position: Vec2, velocity: Vec2, target: Vec2, max_speed: float) -> _SteeringResult:
        desired = target - position
        dist = desired.length()
        if dist < 1e-4:
            return _SteeringResult(Vec2(), 0.0)
        desired = desired.normalize() * max_speed
        steer = desired - velocity
        if steer.length() > max_speed:
            steer = steer.normalize() * max_speed
        return _SteeringResult(steer, 0.0)

    @staticmethod
    def flee(position: Vec2, velocity: Vec2, threat: Vec2, max_speed: float) -> _SteeringResult:
        desired = position - threat
        dist = desired.length()
        if dist < 1e-4:
            return _SteeringResult(Vec2(max_speed, max_speed), 0.0)
        desired = desired.normalize() * max_speed
        steer = desired - velocity
        if steer.length() > max_speed:
            steer = steer.normalize() * max_speed
        return _SteeringResult(steer, 0.0)

    @staticmethod
    def arrive(position: Vec2, velocity: Vec2, target: Vec2, max_speed: float, radius: float = 5.0) -> _SteeringResult:
        to_target = target - position
        dist = to_target.length()
        if dist < radius:
            return _SteeringResult(Vec2(), 0.0)
        if dist > radius * 2.0:
            desired_speed = max_speed
        else:
            desired_speed = max_speed * (dist / (radius * 2.0))
        desired = to_target.normalize() * desired_speed
        steer = desired - velocity
        if steer.length() > max_speed:
            steer = steer.normalize() * max_speed
        return _SteeringResult(steer, 0.0)

    @staticmethod
    def pursuit(position: Vec2, velocity: Vec2, target_pos: Vec2, target_vel: Vec2, max_speed: float) -> _SteeringResult:
        to_target = target_pos - position
        dist = to_target.length()
        if dist < 1e-4:
            return _SteeringResult(Vec2(), 0.0)
        prediction = 10.0
        predicted = target_pos + target_vel * prediction
        return Steering.seek(position, velocity, predicted, max_speed)

    @staticmethod
    def obstacle_avoidance(position: Vec2, velocity: Vec2, obstacles: list, max_speed: float, look_ahead: float) -> _SteeringResult:
        if look_ahead <= 0.0:
            return _SteeringResult(Vec2(), 0.0)
        direction = velocity.normalize() if velocity.length() > 0.0 else Vec2(1.0, 0.0)
        ray_end = position + direction * look_ahead
        closest = None
        min_dist = float("inf")
        for obs in obstacles:
            oc = getattr(obs, "transform", None)
            if not oc:
                continue
            d = abs((ray_end - oc.position).length())
            if d < min_dist:
                min_dist = d
                closest = oc
        if closest and min_dist < 32.0:
            avoid_dir = (position - closest.position).normalize()
            strength = (32.0 - min_dist) / 32.0
            return _SteeringResult(avoid_dir * strength * max_speed, 0.0)
        return _SteeringResult(Vec2(), 0.0)
