import pygame

from engine.ui.widget import Widget

__all__ = ["Panel"]


class Panel(Widget):
    __slots__ = ("bg_color", "border_color", "border_width")

    def __init__(self, rect: pygame.Rect | None = None, bg_color: tuple = (30, 30, 40, 200), border_color: tuple = (80, 80, 90), border_width: int = 1) -> None:
        super().__init__(rect)
        self.bg_color = bg_color
        self.border_color = border_color
        self.border_width = border_width

    def _on_draw(self, surface: pygame.Surface) -> None:
        s = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        s.fill(self.bg_color)
        pygame.draw.rect(s, self.border_color, (0, 0, self.rect.width, self.rect.height), self.border_width)
        surface.blit(s, (self.rect.x, self.rect.y))
