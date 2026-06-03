import pygame

from engine.ui.widget import Widget

__all__ = ["Canvas"]


class Canvas(Widget):
    __slots__ = ("_screen_rect",)

    def __init__(self, screen_rect: pygame.Rect | None = None) -> None:
        super().__init__(screen_rect)
        self._screen_rect = screen_rect if screen_rect else pygame.Rect(0, 0, 1280, 720)

    def world_to_local(self, pos: tuple) -> tuple:
        if self._screen_rect:
            return (pos[0] - self._screen_rect.x, pos[1] - self._screen_rect.y)
        return pos

    def _on_draw(self, surface: pygame.Surface) -> None:
        children = sorted(self.children, key=lambda c: getattr(c, "_z_index", 0))
        for child in children:
            child.draw(surface)
