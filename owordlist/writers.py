from __future__ import annotations

import gzip
from abc import ABC, abstractmethod

from .profile import TargetProfile

class WriterBase(ABC):
    @abstractmethod
    def write(self, word: str) -> None: ...
    @abstractmethod
    def close(self) -> None: ...

class TextWriter(WriterBase):
    def __init__(self, path: str):
        self._f = open(path, "w", encoding="utf-8", errors="ignore")
    def write(self, word: str) -> None:
        self._f.write(word + "\n")
    def close(self) -> None:
        self._f.close()

class GzipWriter(WriterBase):
    def __init__(self, path: str):
        p = path if path.endswith(".gz") else path + ".gz"
        self._f = gzip.open(p, "wt", encoding="utf-8")
        self.path = p
    def write(self, word: str) -> None:
        self._f.write(word + "\n")
    def close(self) -> None:
        self._f.close()

class HashcatWriter(WriterBase):
    """Writes .hcr rule-compatible output — one candidate per line, ASCII-safe."""
    def __init__(self, path: str):
        self._f = open(path, "w", encoding="utf-8", errors="ignore")
    def write(self, word: str) -> None:
        # Filter non-printable, keep ASCII 32–126
        safe = "".join(c for c in word if 32 <= ord(c) <= 126)
        if safe:
            self._f.write(safe + "\n")
    def close(self) -> None:
        self._f.close()

def make_writer(profile: TargetProfile) -> WriterBase:
    path = profile.output_path
    fmt  = profile.output_format.lower()
    if fmt == "gz":
        return GzipWriter(path)
    if fmt == "hashcat":
        return HashcatWriter(path)
    return TextWriter(path)
