__all__ = ["Timer", "Cooldown"]


class Timer:
    __slots__ = ("_duration", "_elapsed", "_loop", "_done", "on_complete")

    def __init__(self, duration: float, loop: bool = False, on_complete: callable = None) -> None:
        self._duration = duration
        self._elapsed = 0.0
        self._loop = loop
        self._done = False
        self.on_complete = on_complete

    def update(self, dt: float) -> bool:
        if self._done and not self._loop:
            return False
        self._elapsed += dt
        if self._elapsed >= self._duration:
            fired = not self._done
            self._done = True
            if self._loop:
                self._elapsed -= self._duration
                if self._elapsed >= self._duration:
                    self._elapsed = 0.0
            if self.on_complete and fired:
                self.on_complete()
            return True
        return False

    def reset(self) -> None:
        self._elapsed = 0.0
        self._done = False

    @property
    def done(self) -> bool:
        return self._done

    @property
    def elapsed(self) -> float:
        return self._elapsed

    @property
    def progress(self) -> float:
        if self._duration <= 0.0:
            return 1.0
        t = self._elapsed / self._duration
        if t > 1.0:
            t = 1.0
        return t


class Cooldown:
    __slots__ = ("_duration", "_remaining")

    def __init__(self, duration: float) -> None:
        self._duration = duration
        self._remaining = 0.0

    def use(self) -> bool:
        if self._remaining <= 0.0:
            self._remaining = self._duration
            return True
        return False

    def update(self, dt: float) -> None:
        self._remaining -= dt
        if self._remaining < 0.0:
            self._remaining = 0.0

    @property
    def ready(self) -> bool:
        return self._remaining <= 0.0

    @property
    def progress(self) -> float:
        if self._duration <= 0.0:
            return 1.0
        t = 1.0 - self._remaining / self._duration
        if t > 1.0:
            t = 1.0
        return t
