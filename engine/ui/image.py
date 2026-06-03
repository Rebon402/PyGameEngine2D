import pygame

from engine.ui.widget import Widget

__all__ = ["ImageView"]


class ImageView(Widget):
    __slots__ = ("surface", "stretch")

    def __init__(self, surface: pygame.Surface | None = None, rect: pygame.Rect | None = None, stretch: bool = False) -> None:
        super().__init__(rect)
        self.surface = surface
        self.stretch = stretch

    def _on_draw(self, surface: pygame.Surface) -> None:
        if not self.surface:
            return
        if self.stretch:
            try:
                scaled = pygame.transform.scale(self.surface, (self.rect.width, self.rect.height))
                surface.blit(scaled, (self.rect.x, self.rect.y))
            except Exception:
                pass
        else:
            surface.blit(self.surface, (self.rect.x, self.rect.y))
