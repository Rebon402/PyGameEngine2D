from engine.ecs.components import AnimatedSprite, Sprite

__all__ = ["AnimatorSystem", "AnimationClip", "AnimationController"]


class AnimatorSystem:
    __slots__ = ()

    @staticmethod
    def update(entities: list, dt: float) -> None:
        for entity in entities:
            if not entity.active:
                continue
            anim_sprite = entity.get_component(AnimatedSprite)
            if anim_sprite and anim_sprite.enabled:
                anim_sprite.update(dt)


class AnimationClip:
    __slots__ = ("name", "frames", "frame_duration", "loop", "events")

    def __init__(self, name: str, frames: list, frame_duration: float = 0.1, loop: bool = True) -> None:
        self.name = name
        self.frames = frames
        self.frame_duration = frame_duration
        self.loop = loop
        self.events: dict[int, callable] = {}


class AnimationController:
    __slots__ = ("_clips", "_current", "_entity", "_parameters", "_transitions")

    def __init__(self, entity=None) -> None:
        self._clips: dict[str, AnimationClip] = {}
        self._current: AnimationClip | None = None
        self._entity = entity
        self._parameters: dict[str, float | bool | int] = {}
        self._transitions: list[dict] = []

    def add_clip(self, clip: AnimationClip) -> None:
        self._clips[clip.name] = clip
        if not self._current:
            self._current = clip

    def set_parameter(self, name: str, value) -> None:
        self._parameters[name] = value
        for trans in self._transitions:
            cond = trans.get("condition")
            if cond and cond(self._parameters):
                self.play(trans["to"])

    def get_parameter(self, name: str):
        return self._parameters.get(name)

    def play(self, name: str, reset: bool = True) -> None:
        clip = self._clips.get(name)
        if not clip:
            return
        self._current = clip
        if self._entity:
            anim_sprite = self._entity.get_component(AnimatedSprite)
            if anim_sprite:
                anim_sprite.play_animation(name, reset=reset)

    def update(self, dt: float, anim_sprite: AnimatedSprite) -> None:
        if not self._current:
            return
        for trans in self._transitions:
            cond = trans.get("condition")
            if cond and trans.get("from") == self._current.name and cond(self._parameters):
                self.play(trans["to"])
                break
