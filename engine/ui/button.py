import pygame

from engine.ui.widget import Widget

__all__ = ["Button"]


class Button(Widget):
    __slots__ = ("_label", "bg_normal", "bg_hover", "bg_pressed", "on_click")

    def __init__(self, rect: pygame.Rect, text: str = "", font_size: int = 16, on_click: callable = None, bg_normal: tuple = (70, 70, 80), bg_hover: tuple = (100, 100, 120), bg_pressed: tuple = (60, 60, 70)) -> None:
        super().__init__(rect)
        self._label_text = text
        self._font = pygame.font.SysFont("Arial", font_size)
        self.bg_normal = bg_normal
        self.bg_hover = bg_hover
        self.bg_pressed = bg_pressed
        self.on_click = on_click
        self._pressed = False

    def on_mouse_down(self, pos: tuple, button: int) -> None:
        if button == 1 and self.contains(pos):
            self._pressed = True

    def on_mouse_up(self, pos: tuple, button: int) -> None:
        if button == 1:
            was_pressed = self._pressed
            self._pressed = False
            if was_pressed and self.contains(pos) and self.on_click:
                self.on_click()

    def on_mouse_move(self, pos: tuple) -> None:
        self._hovered = self.contains(pos)

    def _on_draw(self, surface: pygame.Surface) -> None:
        if self._pressed and self._hovered:
            color = self.bg_pressed
        elif self._hovered:
            color = self.bg_hover
        else:
            color = self.bg_normal
        pygame.draw.rect(surface, color, self.rect)
        pygame.draw.rect(surface, (200, 200, 200), self.rect, 1)
        if self._label_text:
            try:
                text_surf = self._font.render(self._label_text, True, (255, 255, 255))
                x = self.rect.centerx - text_surf.get_width() // 2
                y = self.rect.centery - text_surf.get_height() // 2
                surface.blit(text_surf, (x, y))
            except Exception:
                pass
