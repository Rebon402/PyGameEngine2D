from engine.ecs.entity import Entity
from engine.ecs.registry import ComponentRegistry
from engine.utils.events import EventBus

__all__ = ["Scene"]


class Scene:
    def __init__(self, name: str = "") -> None:
        self.name = name
        self._entities: list[Entity] = []
        self._entities_to_destroy: list[Entity] = []
        self._registry = ComponentRegistry()
        self._event_bus = EventBus()
        self._engine = None
        self._camera = None

    @property
    def event_bus(self) -> EventBus:
        return self._event_bus

    def on_enter(self) -> None:
        pass

    def on_exit(self) -> None:
        pass

    def on_update(self, dt: float) -> None:
        for entity in self._entities:
            if not entity.active:
                continue
            entity._update_scripts(dt)

    def on_draw(self, renderer) -> None:
        pass

    def add_entity(self, entity: Entity) -> Entity:
        if entity not in self._entities:
            self._entities.append(entity)
            entity.scene = self
            for script in entity._scripts:
                script._scene = self
                script._engine = self._engine
        return entity

    def destroy_entity(self, entity: Entity) -> None:
        if entity in self._entities_to_destroy:
            return
        self._entities_to_destroy.append(entity)

    def spawn(self, name: str = "", tag: str = "") -> Entity:
        entity = Entity(name)
        entity.tag = tag
        return self.add_entity(entity)

    def get_entities_by_tag(self, tag: str) -> list[Entity]:
        return [e for e in self._entities if e.tag == tag]

    def get_entities_by_name(self, name: str) -> list[Entity]:
        return [e for e in self._entities if e.name == name]

    def _process_destroy_queue(self) -> None:
        for entity in self._entities_to_destroy:
            self._registry.unregister_entity(entity)
            for child in list(entity._children):
                self.destroy_entity(child)
            for script in list(entity._scripts):
                try:
                    script.on_destroy()
                except Exception:
                    pass
            if entity in self._entities:
                self._entities.remove(entity)
        self._entities_to_destroy.clear()

    def set_camera(self, camera) -> None:
        self._camera = camera
