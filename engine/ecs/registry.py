from engine.ecs.entity import Entity

__all__ = ["ComponentRegistry"]


class ComponentRegistry:
    __slots__ = ("_index",)

    def __init__(self) -> None:
        self._index: dict[type, list[Entity]] = {}

    def register_entity(self, entity: Entity) -> None:
        for cls in entity._components:
            self._index.setdefault(cls, []).append(entity)

    def unregister_entity(self, entity: Entity) -> None:
        for cls, entities in self._index.items():
            if entity in entities:
                entities.remove(entity)

    def get_entities_with(self, cls) -> list[Entity]:
        return list(self._index.get(cls, []))

    def invalidate(self, entity: Entity, cls: type) -> None:
        entities = self._index.get(cls)
        if entities and entity in entities:
            entities.remove(entity)

    def clear(self) -> None:
        self._index.clear()
