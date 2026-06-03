import pygame

from engine.ui.widget import Widget
from engine.utils.color_utils import hex_to_rgb

__all__ = ["Label"]


class Label(Widget):
    __slots__ = ("text", "font", "color", "align")

    def __init__(self, text: str = "", font: pygame.font.Font | None = None, color: tuple = (255, 255, 255), rect: pygame.Rect | None = None, align: str = "left") -> None:
        super().__init__(rect)
        self.text = text
        self.font = font if font else pygame.font.SysFont("Arial", 16)
        self.color = color
        self.align = align

    def _on_draw(self, surface: pygame.Surface) -> None:
        if not self.font:
            return
        try:
            text_surf = self.font.render(self.text, True, self.color)
            x = self.rect.x
            y = self.rect.y
            if self.align == "center":
                x = self.rect.centerx - text_surf.get_width() // 2
            elif self.align == "right":
                x = self.rect.right - text_surf.get_width()
            surface.blit(text_surf, (x, y))
        except Exception:
            pass
