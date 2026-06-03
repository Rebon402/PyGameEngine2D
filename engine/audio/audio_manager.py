import math

import pygame

from engine.io.asset import AssetManager
from engine.math.vec2 import Vec2
from engine.audio.audio_bus import AudioBus

__all__ = ["AudioManager"]


class AudioManager:
    __slots__ = (
        "_assets",
        "_music_vol",
        "_sfx_vol",
        "_master_vol",
        "_channels",
        "_next_channel",
        "_buses",
        "_channel_bus",
    )

    def __init__(self, assets: AssetManager, config) -> None:
        self._assets = assets
        self._music_vol = config.music_volume
        self._sfx_vol = config.sfx_volume
        self._master_vol = config.master_volume
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        pygame.mixer.set_num_channels(32)
        self._channels = list(range(32))
        self._next_channel = 0
        self._buses: dict[str, AudioBus] = {}
        self._channel_bus: dict[int, str] = {}
        for bus_name, ch_list in [("music", [0]), ("sfx", list(range(1, 20))), ("ui", list(range(20, 32)))]:
            bus = AudioBus(bus_name, ch_list)
            self._buses[bus_name] = bus
            bus.set_volume(self._master_vol * getattr(self, f"_{bus_name}_vol"))
            for ch in ch_list:
                self._channel_bus[ch] = bus_name

    def _next(self) -> int:
        ch = self._next_channel
        self._next_channel = (self._next_channel + 1) % 32
        return ch

    def play_sfx(self, path: str, volume: float = 1.0, loops: int = 0, bus: str = "sfx") -> int:
        try:
            snd = self._assets.load(path)
        except Exception:
            return -1
        channel = pygame.mixer.Channel(self._next())
        channel.set_volume(self._buses.get(bus, self._buses["sfx"]).effective_volume * volume)
        channel.play(snd, loops=loops)
        return self._next()

    def play_music(self, path: str, loops: int = -1, fade_ms: int = 0) -> None:
        try:
            music = self._assets.load(path)
        except Exception:
            return
        try:
            if fade_ms > 0:
                pygame.mixer.music.fadeout(fade_ms)
                pygame.mixer.music.load(path if hasattr(music, "filename") else path)
                pygame.mixer.music.play(loops=loops, fade_ms=fade_ms)
            else:
                pygame.mixer.music.load(path if hasattr(music, "filename") else path)
                pygame.mixer.music.play(loops=loops)
        except Exception:
            pass
        pygame.mixer.music.set_volume(self._master_vol * self._music_vol)

    def stop_music(self, fade_ms: int = 0) -> None:
        if fade_ms > 0:
            pygame.mixer.music.fadeout(fade_ms)
        else:
            pygame.mixer.music.stop()

    def pause_music(self) -> None:
        pygame.mixer.music.pause()

    def resume_music(self) -> None:
        pygame.mixer.music.unpause()

    def set_music_volume(self, v: float) -> None:
        self._music_vol = max(0.0, min(1.0, v))
        pygame.mixer.music.set_volume(self._master_vol * self._music_vol)

    def set_sfx_volume(self, v: float) -> None:
        self._sfx_vol = max(0.0, min(1.0, v))
        bus = self._buses.get("sfx")
        if bus:
            bus.set_volume(self._master_vol * self._sfx_vol)

    def set_master_volume(self, v: float) -> None:
        self._master_vol = max(0.0, min(1.0, v))
        for name, bus in self._buses.items():
            bus.set_volume(self._master_vol * getattr(self, f"_{name}_vol", 1.0))

    def get_bus(self, name: str) -> AudioBus:
        return self._buses.get(name)

    def set_bus_volume(self, name: str, volume: float) -> None:
        bus = self._buses.get(name)
        if bus:
            bus.set_volume(volume)

    def stop_channel(self, channel: int) -> None:
        pygame.mixer.Channel(channel).stop()

    def stop_all(self) -> None:
        pygame.mixer.stop()
        pygame.mixer.music.stop()

    def play_3d(self, path: str, source_pos: Vec2, listener_pos: Vec2, max_dist: float = 500.0) -> None:
        dist = source_pos.distance_to(listener_pos)
        if dist > max_dist:
            return
        volume = max(0.0, 1.0 - dist / max_dist)
        dx = source_pos.x - listener_pos.x
        dy = source_pos.y - listener_pos.y
        dist_len = math.sqrt(dx * dx + dy * dy)
        if dist_len > 0.0:
            pan = max(-1.0, min(1.0, dx / dist_len if max_dist > 0 else 0.0))
        else:
            pan = 0.0
        try:
            snd = self._assets.load(path)
        except Exception:
            return
        channel = pygame.mixer.Channel(self._next())
        left_vol = self._sfx_vol * self._master_vol * volume * (1.0 if pan >= 0 else 1.0 + pan)
        right_vol = self._sfx_vol * self._master_vol * volume * (1.0 if pan <= 0 else 1.0 - pan)
        channel.set_volume(max(0.0, left_vol), max(0.0, right_vol))
        channel.play(snd)
