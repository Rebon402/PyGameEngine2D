import pygame
import sys

from engine.config import EngineConfig
from engine.core import Engine
from game.entities import create_player, create_enemy, create_collectible
from game.scenes import GameScene, MenuScene, PauseScene
from game.scripts import PlayerScript, EnemyScript, CollectibleScript


def create_engine() -> Engine:
    config = EngineConfig(
        title="test",
        width=1280,
        height=720,
        target_fps=60,
        vsync=True,
        gravity=980.0,
        pixel_art=False,
        debug_overlay=False,
        use_pymunk=False,
    )
    engine = Engine(config)
    
    game_scene = GameScene()
    engine._scene_manager.add_scene(game_scene)
    engine._scene_manager.switch("game")
    
    input_manager = engine.input
    input_manager.bind_action("move_right", pygame.K_d, pygame.K_RIGHT)
    input_manager.bind_action("move_left", pygame.K_a, pygame.K_LEFT)
    input_manager.bind_action("jump", pygame.K_w, pygame.K_UP)
    
    return engine


def main() -> None:
    engine = create_engine()
    engine.run()


if __name__ == "__main__":
    main()
