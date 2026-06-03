import pygame

__all__ = ["InputManager"]


class InputManager:
    __slots__ = (
        "_keys_pressed",
        "_keys_held",
        "_keys_released",
        "_mouse_pressed",
        "_mouse_held",
        "_mouse_released",
        "_mouse_pos",
        "_mouse_delta",
        "_mouse_scroll",
        "_actions",
        "_axis_values",
    )

    def __init__(self) -> None:
        self._keys_pressed: set[int] = set()
        self._keys_held: set[int] = set()
        self._keys_released: set[int] = set()
        self._mouse_pressed: dict[int, bool] = {1: False, 2: False, 3: False, 4: False, 5: False}
        self._mouse_held: dict[int, bool] = {1: False, 2: False, 3: False, 4: False, 5: False}
        self._mouse_released: dict[int, bool] = {1: False, 2: False, 3: False, 4: False, 5: False}
        self._mouse_pos = (0.0, 0.0)
        self._mouse_delta = (0.0, 0.0)
        self._mouse_scroll = 0
        self._actions: dict[str, set[int]] = {}
        self._axis_values: dict[str, float] = {}

    def bind_action(self, name: str, *keys: int) -> None:
        self._actions.setdefault(name, set()).update(keys)

    def unbind_action(self, name: str) -> None:
        self._actions.pop(name, None)

    def action_pressed(self, name: str) -> bool:
        return bool(self._actions.get(name, set()) & self._keys_pressed)

    def action_held(self, name: str) -> bool:
        return bool(self._actions.get(name, set()) & self._keys_held)

    def action_released(self, name: str) -> bool:
        return bool(self._actions.get(name, set()) & self._keys_released)

    def bind_axis(self, name: str, positive_key: int, negative_key: int) -> None:
        self._axis_values[name] = 0.0
        self._actions.setdefault(f"__axis_pos_{name}", set()).add(positive_key)
        self._actions.setdefault(f"__axis_neg_{name}", set()).add(negative_key)

    def get_axis(self, name: str) -> float:
        pos = f"__axis_pos_{name}"
        neg = f"__axis_neg_{name}"
        pv = self._actions.get(pos, set())
        nv = self._actions.get(neg, set())
        val = 0.0
        if pv & self._keys_held:
            val += 1.0
        if nv & self._keys_held:
            val -= 1.0
        self._axis_values[name] = val
        return val

    def update(self) -> None:
        self._keys_pressed.clear()
        self._keys_released.clear()
        for btn in self._mouse_pressed:
            self._mouse_pressed[btn] = False
            self._mouse_released[btn] = False
        self._mouse_delta = (0.0, 0.0)
        self._mouse_scroll = 0

    def process_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            self._keys_held.add(event.key)
            self._keys_pressed.add(event.key)
            self._keys_released.discard(event.key)
        elif event.type == pygame.KEYUP:
            self._keys_released.add(event.key)
            self._keys_held.discard(event.key)
            self._keys_pressed.discard(event.key)
        elif event.type == pygame.MOUSEMOTION:
            new_x, new_y = event.pos
            old_x, old_y = self._mouse_pos
            self._mouse_delta = (new_x - old_x, new_y - old_y)
            self._mouse_pos = (new_x, new_y)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            btn = event.button
            if btn in self._mouse_held:
                self._mouse_held[btn] = True
                self._mouse_pressed[btn] = True
        elif event.type == pygame.MOUSEBUTTONUP:
            btn = event.button
            if btn in self._mouse_held:
                self._mouse_held[btn] = False
                self._mouse_released[btn] = True
        elif event.type == pygame.MOUSEWHEEL:
            self._mouse_scroll = event.y

    def is_pressed(self, key: int) -> bool:
        return key in self._keys_pressed

    def is_held(self, key: int) -> bool:
        return key in self._keys_held

    def is_released(self, key: int) -> bool:
        return key in self._keys_released

    def mouse_pressed(self, btn: int = 1) -> bool:
        return self._mouse_pressed.get(btn, False)

    def mouse_held(self, btn: int = 1) -> bool:
        return self._mouse_held.get(btn, False)

    def mouse_released(self, btn: int = 1) -> bool:
        return self._mouse_released.get(btn, False)

    @property
    def mouse_pos(self) -> tuple:
        return self._mouse_pos

    @property
    def mouse_delta(self) -> tuple:
        return self._mouse_delta

    @property
    def scroll(self) -> int:
        return self._mouse_scroll
