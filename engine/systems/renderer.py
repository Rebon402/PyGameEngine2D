import pygame
from collections import namedtuple

from engine.ecs.components import Camera
from engine.math.vec2 import Vec2

RenderItem = namedtuple("RenderItem", ["surface", "pos_x", "pos_y", "flip_x", "flip_y", "alpha", "sort_key"])

__all__ = ["RenderLayer", "Renderer", "RenderItem"]


class RenderLayer:
    __slots__ = ("index", "name", "visible", "dirty")

    def __init__(self, index: int = 0, name: str = "") -> None:
        self.index = index
        self.name = name
        self.visible = True
        self.dirty = True


class Renderer:
    __slots__ = (
        "_screen",
        "_config",
        "_camera",
        "_layers",
        "_dirty_rects",
        "_clear_color",
        "_draw_calls",
        "_bg_surface",
    )

    def __init__(self, screen, config, camera: Camera) -> None:
        self._screen = screen
        self._config = config
        self._camera = camera
        self._layers: dict[int, list] = {}
        self._dirty_rects: list = []
        self._clear_color = config.background_color
        self._draw_calls = 0
        self._bg_surface = pygame.Surface((config.width, config.height))
        self._bg_surface.fill(self._clear_color)

    def begin_frame(self) -> None:
        self._layers.clear()
        self._draw_calls = 0
        if self._config.fullscreen or True:
            self._screen.fill(self._clear_color)

    def submit(self, surface: pygame.Surface, world_pos: Vec2, layer: int = 0, flip_x: bool = False, flip_y: bool = False, alpha: int = 255) -> None:
        screen_pos = self._camera.world_to_screen(world_pos, (self._config.width, self._config.height))
        sx, sy = int(screen_pos.x), int(screen_pos.y)
        sw, sh = screen_pos.x + surface.get_width(), screen_pos.y + surface.get_height()
        view_rect = self._camera.get_view_rect((self._config.width, self._config.height))
        if not view_rect.colliderect(pygame.Rect(sx, sy, surface.get_width(), surface.get_height())):
            return
        if alpha != 255:
            surface = surface.copy()
            surface.set_alpha(alpha)
        if flip_x or flip_y:
            surface = pygame.transform.flip(surface, flip_x, flip_y)
        list_inner = self._layers.get(layer)
        if list_inner is None:
            list_inner = []
            self._layers[layer] = list_inner
        list_inner.append(RenderItem(surface, sx, sy, flip_x, flip_y, alpha, sy))
        self._draw_calls += 1

    def submit_rect(self, world_rect: pygame.FRect, color: tuple, layer: int = 0, width: int = 0) -> None:
        screen_pos = self._camera.world_to_screen(Vec2(world_rect.x, world_rect.y), (self._config.width, self._config.height))
        w = world_rect.w * self._camera.zoom
        h = world_rect.h * self._camera.zoom
        surf = pygame.Surface((int(w), int(h)), pygame.SRCALPHA)
        if width > 0:
            pygame.draw.rect(surf, color, (0, 0, int(w), int(h)), width=width)
        else:
            pygame.draw.rect(surf, color, (0, 0, int(w), int(h)))
        list_inner = self._layers.get(layer)
        if list_inner is None:
            list_inner = []
            self._layers[layer] = list_inner
        list_inner.append(RenderItem(surf, int(screen_pos.x), int(screen_pos.y), False, False, 255, int(screen_pos.y)))
        self._draw_calls += 1

    def submit_circle(self, world_pos: Vec2, radius: float, color: tuple, layer: int = 0, width: int = 0) -> None:
        screen_pos = self._camera.world_to_screen(world_pos, (self._config.width, self._config.height))
        r = int(radius * self._camera.zoom)
        surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        if width > 0:
            pygame.draw.circle(surf, color, (r, r), r, width=width)
        else:
            pygame.draw.circle(surf, color, (r, r), r)
        list_inner = self._layers.get(layer)
        if list_inner is None:
            list_inner = []
            self._layers[layer] = list_inner
        list_inner.append(RenderItem(surf, int(screen_pos.x - r), int(screen_pos.y - r), False, False, 255, int(screen_pos.y)))
        self._draw_calls += 1

    def submit_line(self, start: Vec2, end: Vec2, color: tuple, layer: int = 0, width: int = 1) -> None:
        ss = self._camera.world_to_screen(start, (self._config.width, self._config.height))
        se = self._camera.world_to_screen(end, (self._config.width, self._config.height))
        surf = pygame.Surface((self._config.width, self._config.height), pygame.SRCALPHA)
        pygame.draw.line(surf, color, (ss.x, ss.y), (se.x, se.y), width)
        list_inner = self._layers.get(layer)
        if list_inner is None:
            list_inner = []
            self._layers[layer] = list_inner
        list_inner.append(RenderItem(surf, 0, 0, False, False, 255, 0))
        self._draw_calls += 1

    def submit_text(self, text: str, font: pygame.font.Font, world_pos: Vec2, color: tuple, layer: int = 999) -> None:
        screen_pos = self._camera.world_to_screen(world_pos, (self._config.width, self._config.height))
        surf = font.render(text, True, color)
        list_inner = self._layers.get(layer)
        if list_inner is None:
            list_inner = []
            self._layers[layer] = list_inner
        list_inner.append(RenderItem(surf, int(screen_pos.x), int(screen_pos.y), False, False, 255, int(screen_pos.y)))
        self._draw_calls += 1

    def submit_ui(self, surface: pygame.Surface, screen_pos: Vec2, layer: int = 1000) -> None:
        list_inner = self._layers.get(layer)
        if list_inner is None:
            list_inner = []
            self._layers[layer] = list_inner
        list_inner.append(RenderItem(surface, int(screen_pos.x), int(screen_pos.y), False, False, 255, int(screen_pos.y)))
        self._draw_calls += 1

    def end_frame(self) -> None:
        screen = self._screen
        sorted_keys = sorted(self._layers.keys())
        for key in sorted_keys:
            items = self._layers[key]
            items.sort(key=lambda item: item.sort_key)
            for item in items:
                screen.blit(item.surface, (item.pos_x, item.pos_y))
        pygame.display.flip()

    def set_camera(self, cam: Camera) -> None:
        self._camera = cam

    @property
    def draw_calls(self) -> int:
        return self._draw_calls

    def world_to_screen(self, pos: Vec2) -> Vec2:
        return self._camera.world_to_screen(pos, (self._config.width, self._config.height))
