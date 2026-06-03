from engine.ecs.components import AnimatedSprite, Collider, ParticleEmitter, RigidBody, Sprite, Transform
from engine.ecs.script import Script
from engine.math.vec2 import Vec2

__all__ = ["Entity"]


class Entity:
    _id_counter = 0

    __slots__ = (
        "id",
        "name",
        "tag",
        "active",
        "transform",
        "_components",
        "_scripts",
        "_children",
        "_parent",
        "scene",
        "_started",
    )

    def __init__(self, name: str = "") -> None:
        self.id = Entity._id_counter
        Entity._id_counter += 1
        self.name = name
        self.tag = ""
        self.active = True
        self.transform = Transform()
        self._components: dict[type, object] = {}
        self._scripts: list[Script] = []
        self._children: list[Entity] = []
        self._parent: Entity | None = None
        self.scene = None
        self._started = False

    def add_component(self, comp):
        store: dict = self._components
        cls = type(comp)
        store[cls] = comp
        if self.scene and hasattr(self.scene, "_registry"):
            self.scene._registry.register_entity(self)
        return comp

    def get_component(self, cls):
        return self._components.get(cls)

    def has_component(self, cls) -> bool:
        return cls in self._components

    def remove_component(self, cls) -> None:
        self._components.pop(cls, None)
        if self.scene and hasattr(self.scene, "_registry"):
            self.scene._registry.invalidate(self, cls)

    def require_component(self, cls):
        comp = self._components.get(cls)
        if comp is None:
            raise ValueError(f"Entity {self.id} missing component {cls.__name__}")
        return comp

    def add_script(self, script: Script) -> Script:
        script._entity = self
        script._scene = self.scene
        self._scripts.append(script)
        return script

    def get_script(self, cls):
        for s in self._scripts:
            if isinstance(s, cls):
                return s
        return None

    def remove_script(self, cls) -> None:
        self._scripts = [s for s in self._scripts if not isinstance(s, cls)]

    def add_child(self, entity: Entity) -> None:
        entity._parent = self
        self._children.append(entity)

    def remove_child(self, entity: Entity) -> None:
        if entity in self._children:
            self._children.remove(entity)
            entity._parent = None

    def get_world_position(self) -> Vec2:
        pos = self.transform.position.copy()
        parent = self._parent
        while parent:
            pos = parent.transform.transform_point(pos)
            parent = parent._parent
        return pos

    def get_world_transform(self) -> Transform:
        from engine.math.mat3 import Mat3

        parent = self._parent
        mat = self.transform.world_matrix()
        while parent:
            pmat = parent.transform.world_matrix()
            mat = pmat * mat
            parent = parent._parent
        wt = Transform()
        wt.position = Vec2(mat.m[6], mat.m[7])
        return wt

    def destroy(self) -> None:
        if self.scene:
            self.scene.destroy_entity(self)

    def _update_scripts(self, dt: float) -> None:
        if self._started:
            for s in self._scripts:
                if s.enabled:
                    s.on_update(dt)
        else:
            self._started = True
            for s in self._scripts:
                s.on_start()

    def _start_scripts(self) -> None:
        if not self._started:
            self._started = True
            for s in self._scripts:
                s.on_start()

    @staticmethod
    def reset_id_counter() -> None:
        Entity._id_counter = 0
