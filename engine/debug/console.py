from engine.debug.overlay import DebugOverlay


try:
    from rich.console import Console as _RichConsole
    from rich.table import Table as _RichTable
    from rich.live import Live as _RichLive
    _RICH = True
except ImportError:
    _RICH = False

__all__ = ["DebugConsole"]


class DebugConsole:
    __slots__ = ("_enabled", "_console", "_history")

    def __init__(self) -> None:
        self._enabled = False
        self._console = None
        self._history: list[str] = []

    def enable(self) -> None:
        self._enabled = True
        try:
            if _RICH:
                self._console = _RichConsole()
        except Exception:
            self._console = None

    def disable(self) -> None:
        self._enabled = False

    def toggle(self) -> None:
        if self._enabled:
            self.disable()
        else:
            self.enable()

    def print_entity_table(self, entities: list) -> None:
        if _RICH and self._console:
            table = _RichTable(title="Entities")
            table.add_column("ID", style="cyan")
            table.add_column("Name", style="green")
            table.add_column("Tag", style="yellow")
            table.add_column("Components", style="magenta")
            for e in entities:
                comps = ", ".join(c.__name__ for c in e._components)
                table.add_row(str(e.id), e.name, e.tag, comps)
            self._console.print(table)
        else:
            for e in entities:
                comps = ", ".join(c.__name__ for c in e._components)
                self._history.append(f"{e.id}: {e.name} [{e.tag}] {comps}")

    def print_stats(self, engine) -> None:
        fps_text = ""
        mem_text = ""
        if _RICH and self._console:
            from rich.panel import Panel
            fps_text = f"FPS: {getattr(engine, '_fps', 0):.1f}"
            mem_text = f"RAM: {getattr(engine, '_debug_overlay', DebugOverlay).get_memory_mb():.1f} MB" if engine else "N/A"
            self._console.print(Panel.fit(f"{fps_text}\n{mem_text}", title="Stats"))
        else:
            self._history.append(f"FPS: {getattr(engine, '_fps', 0.0):.1f}")

    def log(self, message: str) -> None:
        self._history.append(message)
