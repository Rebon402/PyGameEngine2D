import pygame

from engine.ui.widget import Widget

__all__ = ["ProgressBar"]


class ProgressBar(Widget):
    __slots__ = ("_value", "bg_color", "fill_color", "border_color")

    def __init__(self, rect: pygame.Rect | None = None, value: float = 1.0, bg_color: tuple = (40, 40, 50), fill_color: tuple = (80, 160, 240), border_color: tuple = (120, 120, 130)) -> None:
        super().__init__(rect)
        self._value = value
        self.bg_color = bg_color
        self.fill_color = fill_color
        self.border_color = border_color

    @property
    def value(self) -> float:
        return self._value

    @value.setter
    def value(self, v: float) -> None:
        self._value = max(0.0, min(1.0, v))

    def _on_draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, self.bg_color, self.rect)
        fill_w = max(0, int(self.rect.width * self._value))
        fill_rect = pygame.Rect(self.rect.x, self.rect.y, fill_w, self.rect.height)
        pygame.draw.rect(surface, self.fill_color, fill_rect)
        pygame.draw.rect(surface, self.border_color, self.rect, 1)
