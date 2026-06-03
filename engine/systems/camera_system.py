from engine.ecs.components import Camera

__all__ = ["CameraSystem"]


class CameraSystem:
    __slots__ = ()

    @staticmethod
    def update(camera: Camera, dt: float) -> None:
        camera.update(dt)

    @staticmethod
    def apply_bounds(camera: Camera) -> None:
        if camera.bounds is None:
            return
        min_x, min_y, max_x, max_y = camera.bounds
        if camera.position.x < min_x:
            camera.position.x = min_x
        if camera.position.y < min_y:
            camera.position.y = min_y
        if camera.position.x > max_x:
            camera.position.x = max_x
        if camera.position.y > max_y:
            camera.position.y = max_y
