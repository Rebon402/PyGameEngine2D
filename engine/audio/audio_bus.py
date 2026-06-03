import pygame

__all__ = ["AudioBus"]


class AudioBus:
    __slots__ = ("name", "volume", "muted", "_channels")

    def __init__(self, name: str, channels: list[int]) -> None:
        self.name = name
        self.volume = 1.0
        self.muted = False
        self._channels = channels

    def set_volume(self, v: float) -> None:
        self.volume = max(0.0, min(1.0, v))
        for ch in self._channels:
            pygame.mixer.Channel(ch).set_volume(self.effective_volume)

    def mute(self) -> None:
        self.muted = True
        for ch in self._channels:
            pygame.mixer.Channel(ch).set_volume(0.0)

    def unmute(self) -> None:
        self.muted = False
        for ch in self._channels:
            pygame.mixer.Channel(ch).set_volume(self.effective_volume)

    @property
    def effective_volume(self) -> float:
        return 0.0 if self.muted else self.volume
