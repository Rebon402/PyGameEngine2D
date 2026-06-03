from dataclasses import dataclass, field

try:
    from screeninfo import get_monitors
    _SCREENINFO = True
except ImportError:
    _SCREENINFO = False

__all__ = ["EngineConfig"]


@dataclass
class EngineConfig:
    title: str = "Game"
    width: int = 1280
    height: int = 720
    target_fps: int = 60
    vsync: bool = True
    gravity: float = 980.0
    pixel_art: bool = False
    master_volume: float = 1.0
    music_volume: float = 0.8
    sfx_volume: float = 1.0
    asset_cache_mb: int = 128
    physics_substeps: int = 2
    max_entities: int = 4096
    background_color: tuple = field(default_factory=lambda: (18, 18, 24))
    debug_overlay: bool = False
    log_level: str = "INFO"
    noise_seed: int = 42
    pathfinding_diagonal: bool = True
    use_pymunk: bool = False
    pymunk_iterations: int = 10
    fullscreen: bool = False
    resizable: bool = False
    save_file: str = "save.json"

    def __post_init__(self) -> None:
        if self.width == 0 or self.height == 0:
            w, h = self._auto_detect_resolution()
            self.width = w
            self.height = h

    def _auto_detect_resolution(self) -> tuple:
        if _SCREENINFO:
            try:
                m = get_monitors()[0]
                return (m.width, m.height)
            except Exception:
                pass
        return (1280, 720)
