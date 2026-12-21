from __future__ import annotations

import hashlib
from abc import ABC, abstractmethod

from .profile import TargetProfile

class DeduplicatorBase(ABC):
    @abstractmethod
    def seen(self, word: str) -> bool: ...
    @abstractmethod
    def add(self, word: str) -> None: ...
    def close(self) -> None: pass

class MemoryDeduplicator(DeduplicatorBase):
    def __init__(self):
        self._set: set[str] = set()
    def seen(self, word: str) -> bool:
        return word in self._set
    def add(self, word: str) -> None:
        self._set.add(word)

class BloomDeduplicator(DeduplicatorBase):
    """Space-efficient approximate dedup (no false negatives, rare false positives)."""
    _BITS = 1 << 23   # ~8 MB
    _HASHES = 5

    def __init__(self):
        self._bits = bytearray(self._BITS // 8)

    def _positions(self, word: str) -> list[int]:
        h = int(hashlib.md5(word.encode()).hexdigest(), 16)
        return [(h >> (i * 17)) % self._BITS for i in range(self._HASHES)]

    def seen(self, word: str) -> bool:
        return all(self._bits[p >> 3] & (1 << (p & 7)) for p in self._positions(word))

    def add(self, word: str) -> None:
        for p in self._positions(word):
            self._bits[p >> 3] |= 1 << (p & 7)

class NoneDeduplicator(DeduplicatorBase):
    def seen(self, word: str) -> bool: return False
    def add(self, word: str) -> None:  pass
def make_deduplicator(profile: TargetProfile) -> DeduplicatorBase:
    mode = profile.dedup_mode
    if mode == "bloom":
        return BloomDeduplicator()
    if mode == "none":
        return NoneDeduplicator()
    return MemoryDeduplicator()
