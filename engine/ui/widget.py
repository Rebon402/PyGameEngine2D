import pygame

from engine.math.vec2 import Vec2

__all__ = ["Widget"]


class Widget:
    __slots__ = (
        "rect",
        "parent",
        "children",
        "visible",
        "enabled",
        "anchor",
        "_z_index",
        "_pressed",
        "_hovered",
    )

    def __init__(self, rect: pygame.Rect | None = None) -> None:
        self.rect = rect if rect else pygame.Rect(0, 0, 100, 100)
        self.parent = None
        self.children: list[Widget] = []
        self.visible = True
        self.enabled = True
        self.anchor = (0.0, 0.0)
        self._z_index = 0
        self._pressed = False
        self._hovered = False

    def add(self, widget: "Widget") -> "Widget":
        widget.parent = self
        self.children.append(widget)
        return widget

    def update(self, dt: float) -> None:
        if not self.enabled or not self.visible:
            return
        for child in self.children:
            child.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        if not self.visible or not self.enabled:
            return
        for child in self.children:
            child.draw(surface)
        self._on_draw(surface)

    def _on_draw(self, surface: pygame.Surface) -> None:
        pass

    def contains(self, pos: tuple) -> bool:
        return self.rect.collidepoint(pos)

    def on_mouse_down(self, pos: tuple, button: int) -> None:
        pass

    def on_mouse_up(self, pos: tuple, button: int) -> None:
        pass

    def on_mouse_move(self, pos: tuple) -> None:
        pass
