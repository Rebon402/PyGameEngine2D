__all__ = ["State", "StateMachine"]


class State:
    __slots__ = ("name", "on_enter", "on_update", "on_exit")

    def __init__(self, name: str) -> None:
        self.name = name
        self.on_enter = None
        self.on_update = None
        self.on_exit = None

    def enter(self) -> None:
        if self.on_enter:
            self.on_enter()

    def update(self, dt: float) -> None:
        if self.on_update:
            self.on_update(dt)

    def exit(self) -> None:
        if self.on_exit:
            self.on_exit()


class StateMachine:
    __slots__ = ("_states", "_current", "_previous")

    def __init__(self) -> None:
        self._states: dict[str, State] = {}
        self._current: State | None = None
        self._previous: State | None = None

    def add_state(self, state: State) -> None:
        self._states[state.name] = state

    def set_state(self, name: str) -> None:
        new_state = self._states.get(name)
        if not new_state:
            return
        if self._current:
            self._current.exit()
            self._previous = self._current
        self._current = new_state
        self._current.enter()

    def update(self, dt: float) -> None:
        if self._current:
            self._current.update(dt)

    @property
    def current(self) -> str:
        return self._current.name if self._current else ""

    @property
    def previous(self) -> str:
        return self._previous.name if self._previous else ""
