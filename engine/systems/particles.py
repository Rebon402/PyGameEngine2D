from engine.ecs.components import ParticleEmitter

__all__ = ["ParticleSystem"]


class ParticleSystem:
    __slots__ = ()

    @staticmethod
    def update(entities: list, dt: float, gravity: Vec2) -> None:
        for entity in entities:
            if not entity.active:
                continue
            emitter = entity.get_component(ParticleEmitter)
            if emitter and emitter.enabled:
                emitter.update(dt, entity.transform.position, gravity)

    @staticmethod
    def draw(entities: list, renderer) -> None:
        for entity in entities:
            if not entity.active:
                continue
            emitter = entity.get_component(ParticleEmitter)
            if emitter and emitter.enabled:
                emitter.draw(renderer._screen, renderer._camera, (renderer._config.width, renderer._config.height))
