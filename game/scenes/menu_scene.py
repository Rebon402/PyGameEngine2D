from engine.scene.scene import Scene

__all__ = ["MenuScene", "PauseScene"]


class MenuScene(Scene):
    def __init__(self) -> None:
        super().__init__("menu")

    def on_enter(self) -> None:
        pass

    def on_update(self, dt: float) -> None:
        super().on_update(dt)

    def on_draw(self, renderer) -> None:
        super().on_draw(renderer)
