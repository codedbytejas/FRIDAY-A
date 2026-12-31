"""Persistent explicit memories (legacy ``memory.json`` format).

Phase 4 will migrate this store to SQLite (see docs/ARCHITECTURE.md).
Until then the JSON shape is normalised on every read so a partial or
hand-edited file can never crash a request, and writes are atomic.
"""

import threading

from backend.json_store import load_json, save_json

_LOCK = threading.Lock()

_DEFAULT = {"name": "", "preferences": {}, "interests": [], "facts": []}


def _normalize(data) -> dict:
    memory = {"name": "", "preferences": {}, "interests": [], "facts": []}
    if not isinstance(data, dict):
        return memory
    if isinstance(data.get("name"), str):
        memory["name"] = data["name"]
    if isinstance(data.get("preferences"), dict):
        memory["preferences"] = data["preferences"]
    if isinstance(data.get("interests"), list):
        memory["interests"] = [i for i in data["interests"] if isinstance(i, str)]
    if isinstance(data.get("facts"), list):
        memory["facts"] = [f for f in data["facts"] if isinstance(f, str)]
    return memory


def load_memory(path):
    return _normalize(load_json(path, _DEFAULT, normalize=None))


def save_memory(path, memory) -> None:
    save_json(path, _normalize(memory))


def add_fact(path, fact: str) -> dict:
    with _LOCK:
        memory = load_memory(path)
        if fact not in memory["facts"]:
            memory["facts"].append(fact)
            save_memory(path, memory)
        return memory


def clear_facts(path) -> dict:
    with _LOCK:
        memory = load_memory(path)
        memory["facts"] = []
        save_memory(path, memory)
        return memory


def delete_fact(path, index: int):
    """Return the removed fact, or None if the index is out of range."""
    with _LOCK:
        memory = load_memory(path)
        if index < 0 or index >= len(memory["facts"]):
            return None
        removed = memory["facts"].pop(index)
        save_memory(path, memory)
        return removed
