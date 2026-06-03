import math

from engine.math.easing import get_easing

__all__ = ["Tween", "TweenManager"]


class Tween:
    __slots__ = ("_target", "_property", "_start", "_end", "_duration", "_elapsed", "_easing", "_loop", "_yoyo", "_pingpong", "_done", "_on_update", "_on_complete")

    def __init__(self, target, property_name: str, end_value, duration: float, easing=..., loop: bool = False, yoyo: bool = False, on_complete: callable = None) -> None:
        self._target = target
        self._property = property_name
        self._start = getattr(target, property_name)
        self._end = end_value
        self._duration = max(0.001, duration)
        self._elapsed = 0.0
        self._easing = easing if easing is not ... else get_easing("linear")
        self._loop = loop
        self._yoyo = yoyo
        self._pingpong = False
        self._done = False
        self._on_complete = on_complete

    def update(self, dt: float) -> bool:
        if self._done and not self._loop:
            return False
        self._elapsed += dt
        if self._yoyo and self._elapsed / self._duration >= 1.0:
            self._pingpong = not self._pingpong
            self._elapsed = 0.0
            self._start, self._end = self._end, self._start
        t = self._elapsed / self._duration
        if t >= 1.0:
            t = 1.0
            if self._loop and not self._yoyo:
                self._start = self._end
                self._elapsed = 0.0
                if self._on_complete:
                    self._on_complete()
                return True
            if self._loop and self._yoyo:
                self._elapsed = 0.0
                self._start, self._end = self._end, self._start
                return False
            self._done = True
        eased_t = self._easing(t)
        val = self._start + (self._end - self._start) * eased_t
        try:
            setattr(self._target, self._property, val)
        except AttributeError:
            pass
        if self._done and self._on_complete:
            self._on_complete()
        return True

    @property
    def done(self) -> bool:
        return self._done


class TweenManager:
    __slots__ = ("_tweens",)

    def __init__(self) -> None:
        self._tweens: list[Tween] = []

    def create(self, target, property_name: str, end_value, duration: float, easing=..., loop: bool = False, yoyo: bool = False, on_complete: callable = None) -> Tween:
        tw = Tween(target, property_name, end_value, duration, easing if easing is not ... else get_easing("linear"), loop, yoyo, on_complete)
        self._tweens.append(tw)
        return tw

    def update(self, dt: float) -> None:
        alive = []
        for tw in self._tweens:
            active = tw.update(dt)
            if active or not tw.done:
                alive.append(tw)
        self._tweens = alive
