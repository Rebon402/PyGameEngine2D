import collections
import time

try:
    import attr
    _ATTRS = True
except ImportError:
    _ATTRS = False

from dataclasses import dataclass, field

__all__ = ["Event", "EventBus"]


def _make_event_class():
    if _ATTRS:

        @attr.s(slots=True, auto_attribs=True)
        class EventAttrs:
            name: str = "event"
            data: dict = field(default_factory=dict)
            consumed: bool = False

            def consume(self) -> None:
                self.consumed = True

        return EventAttrs
    else:

        @dataclass
        class EventDataclass:
            name: str = "event"
            data: dict = field(default_factory=dict)
            consumed: bool = False

            def consume(self) -> None:
                self.consumed = True

        return EventDataclass


Event = _make_event_class()


class EventBus:
    __slots__ = ("_listeners", "_queue", "_once")

    def __init__(self) -> None:
        self._listeners: dict[str, list[callable]] = {}
        self._queue: collections.deque = collections.deque()
        self._once: dict[str, list[callable]] = {}

    def subscribe(self, name: str, callback: callable) -> None:
        self._listeners.setdefault(name, []).append(callback)

    def subscribe_once(self, name: str, callback: callable) -> None:
        self._once.setdefault(name, []).append(callback)

    def unsubscribe(self, name: str, callback: callable) -> None:
        listeners = self._listeners.get(name)
        if listeners:
            try:
                listeners.remove(callback)
            except ValueError:
                pass
        once = self._once.get(name)
        if once:
            try:
                once.remove(callback)
            except ValueError:
                pass

    def emit(self, name: str, **data) -> None:
        self._queue.append((name, data))

    def emit_immediate(self, name: str, **data) -> None:
        listeners = self._listeners.get(name, [])
        for cb in listeners[:]:
            cb(name, **data)
        once = self._once.get(name, [])
        if once:
            for cb in once:
                cb(name, **data)
            self._once[name] = []

    def process(self) -> None:
        while self._queue:
            name, data = self._queue.popleft()
            listeners = self._listeners.get(name, [])
            for cb in listeners:
                cb(name, **data)
            once = self._once.get(name, [])
            if once:
                for cb in once:
                    cb(name, **data)
                self._once[name] = []

    def clear(self) -> None:
        self._queue.clear()
        self._listeners.clear()
        self._once.clear()

    def listener_count(self, name: str) -> int:
        return len(self._listeners.get(name, []))
