import json
import os

from dataclasses import dataclass, field

__all__ = ["SaveData", "SaveManager"]


@dataclass
class SaveData:
    version: int = 1
    data: dict = field(default_factory=dict)

    def set(self, key: str, value) -> None:
        self.data[key] = value

    def get(self, key: str, default=None):
        return self.data.get(key, default)

    def has(self, key: str) -> bool:
        return key in self.data


class SaveManager:
    __slots__ = ("_path", "_data")

    def __init__(self, path: str) -> None:
        self._path = path
        self._data = SaveData()
        self._data.data = {}

    def save(self) -> None:
        os.makedirs(os.path.dirname(self._path) if os.path.dirname(self._path) else ".", exist_ok=True)
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump(self._data.data, f)

    def load(self) -> bool:
        if not os.path.exists(self._path):
            return False
        try:
            with open(self._path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self._data.data = data
            return True
        except Exception:
            return False

    def reset(self) -> None:
        self._data = SaveData()
        self._data.data = {}

    def set(self, key: str, value) -> None:
        self._data.set(key, value)

    def get(self, key: str, default=None):
        return self._data.get(key, default)

    @property
    def data(self) -> SaveData:
        return self._data
