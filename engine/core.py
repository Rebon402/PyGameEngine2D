import pygame

from engine.config import EngineConfig
from engine.ecs.components import Collider, RigidBody
from engine.ecs.entity import Entity
from engine.ecs.registry import ComponentRegistry
from engine.io.asset import AssetManager
from engine.io.input import InputManager
from engine.io.save import SaveManager
from engine.math.vec2 import Vec2
from engine.scene.scene_manager import SceneManager
from engine.systems.camera_system import CameraSystem
from engine.systems.physics import PhysicsWorld
from engine.systems.renderer import Camera, Renderer

__all__ = ["Engine"]


class Engine:
    __slots__ = (
        "_config",
        "_screen",
        "_running",
        "_clock",
        "_delta",
        "_input",
        "_assets",
        "_save_manager",
        "_scene_manager",
        "_physics",
        "_renderer",
        "_camera",
        "_camera_system",
        "_debug_overlay",
        "_profiler",
        "_event_bus",
    )

    def __init__(self, config: EngineConfig | None = None) -> None:
        if config is None:
            config = EngineConfig()
        self._config = config
        pygame.init()
        flags = 0
        if config.fullscreen:
            flags |= pygame.FULLSCREEN | pygame.SCALED
        if config.resizable:
            flags |= pygame.RESIZABLE
        self._screen = pygame.display.set_mode((config.width, config.height), flags, vsync=1 if config.vsync else 0)
        pygame.display.set_caption(config.title)
        self._running = True
        self._clock = pygame.time.Clock()
        self._delta = 0.0
        self._input = InputManager()
        self._assets = AssetManager("assets", config.asset_cache_mb * 1024 * 1024)
        self._save_manager = SaveManager(config.save_file)
        self._scene_manager = SceneManager(engine=self)
        self._camera = Camera()
        self._camera.viewport = (0, 0, config.width, config.height)
        self._camera_system = CameraSystem()
        self._physics = PhysicsWorld(Vec2(0.0, config.gravity), config.physics_substeps, config.use_pymunk, config.pymunk_iterations)
        self._renderer = Renderer(self._screen, config, self._camera)
        self._debug_overlay = None
        self._profiler = None

    def run(self) -> None:
        from engine.debug.overlay import DebugOverlay
        from engine.debug.profiler import Profiler
        
        self._debug_overlay = DebugOverlay()
        self._profiler = Profiler()
        if self._config.debug_overlay:
            self._debug_overlay.enable()
            self._profiler.enable()
        while self._running:
            dt = self._clock.tick(self._config.target_fps) / 1000.0
            if dt > 0.1:
                dt = 0.1
            self._delta = dt
            self._process_events()
            self._update(dt)
            self._profiler.stop("update")
            self._draw()
            self._profiler.stop("draw")
            if self._config.debug_overlay:
                self._debug_overlay.update(dt)
                self._debug_overlay.draw(self._screen, self)
            pygame.display.flip()
        pygame.quit()

    def _process_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self._running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_F3:
                if self._debug_overlay:
                    self._debug_overlay.toggle()
            self._input.process_event(event)

    def _update(self, dt: float) -> None:
        if self._profiler and hasattr(self._profiler, "_enabled"):
            pass
        self._input.update()
        self._scene_manager.update(dt)
        scene = self._scene_manager.current
        if scene:
            entities = scene._entities
            self._physics.update(entities, dt)
            triggers = self._physics.get_triggers()
            if triggers:
                event_bus = scene._event_bus
                for info in triggers:
                    event_bus.emit_immediate(info.entity_a.tag, entity=info.entity_b)
                    event_bus.emit_immediate(info.entity_b.tag, entity=info.entity_a)
            self._camera_system.update(self._camera, dt)
        from engine.systems.particles import ParticleSystem
        tween_manager = getattr(self, "_tween_manager", None)
        if tween_manager:
            tween_manager.update(dt)

    def _draw(self) -> None:
        self._renderer.begin_frame()
        scene = self._scene_manager.current
        if scene:
            scene.on_draw(self._renderer)
        self._renderer.end_frame()

    @property
    def delta(self) -> float:
        return self._delta

    @property
    def input(self) -> InputManager:
        return self._input

    @property
    def assets(self) -> AssetManager:
        return self._assets

    @property
    def scene_manager(self) -> SceneManager:
        return self._scene_manager

    @property
    def physics(self) -> PhysicsWorld:
        return self._physics

    @property
    def camera(self) -> Camera:
        return self._camera

    @property
    def renderer(self) -> Renderer:
        return self._renderer

    @property
    def save_manager(self) -> SaveManager:
        return self._save_manager
