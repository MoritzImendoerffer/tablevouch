"""Ports and adapters: the core names what it needs; the edges supply it.

Run: python docs/patterns/examples/07_ports.py
Plain Python, no dependency. The example stores results in a folder and in memory through one port.
"""
from __future__ import annotations

import json
import tempfile
from pathlib import Path
from typing import Protocol


class Store(Protocol):
    """A port: what the core needs from storage, and nothing about where the bytes go."""

    def exists(self, key: str) -> bool: ...
    def write(self, key: str, data: bytes) -> None: ...
    def read(self, key: str) -> bytes: ...


class FolderStore:
    """An adapter for a local folder."""

    def __init__(self, root: Path) -> None:
        self.root = root

    def exists(self, key: str) -> bool:
        return (self.root / key).exists()

    def write(self, key: str, data: bytes) -> None:
        path = self.root / key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def read(self, key: str) -> bytes:
        return (self.root / key).read_bytes()


class MemoryStore:
    """An adapter for tests. An adapter for S3-compatible object storage has the same three methods."""

    def __init__(self) -> None:
        self.objects: dict[str, bytes] = {}

    def exists(self, key: str) -> bool:
        return key in self.objects

    def write(self, key: str, data: bytes) -> None:
        self.objects[key] = data

    def read(self, key: str) -> bytes:
        return self.objects[key]


def convert(doc_id: str, store: Store, parse) -> str:
    """Core logic: parse a document once. It never imports a storage library."""
    key = f"{doc_id}/run.json"
    if store.exists(key):
        return "skipped"  # a second run, or a restart after an interruption, costs nothing
    store.write(key, json.dumps(parse(doc_id)).encode())
    return "parsed"


if __name__ == "__main__":
    calls = []

    def fake_parse(doc_id: str) -> dict:
        calls.append(doc_id)
        return {"doc_id": doc_id, "tables": 3}

    with tempfile.TemporaryDirectory() as folder:
        for store in (MemoryStore(), FolderStore(Path(folder))):
            results = [convert("doc-a", store, fake_parse), convert("doc-a", store, fake_parse)]
            print(f"{type(store).__name__:12} {results} stored: {json.loads(store.read('doc-a/run.json'))}")
            assert results == ["parsed", "skipped"]
    assert calls == ["doc-a", "doc-a"]  # once per store
