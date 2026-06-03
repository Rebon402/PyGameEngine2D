import time

__all__ = ["Profiler"]


class Profiler:
    __slots__ = ("_records", "_start", "_enabled")

    def __init__(self) -> None:
        self._records: dict[str, float] = {}
        self._start = 0.0
        self._enabled = False

    def enable(self) -> None:
        self._enabled = True

    def disable(self) -> None:
        self._enabled = False

    def start(self, name: str) -> None:
        if not self._enabled:
            return
        self._start = time.perf_counter()
        self._records[name] = 0.0

    def stop(self, name: str) -> None:
        if not self._enabled:
            return
        elapsed = time.perf_counter() - self._start
        self._records[name] = self._records.get(name, 0.0) + elapsed

    def report(self) -> dict:
        if not self._enabled:
            return {}
        result = dict(self._records)
        self._records.clear()
        return result
