import sys
from pathlib import Path
from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import backend.main as main_module  # noqa: E402
import backend.reminder_engine as reminder_engine  # noqa: E402


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """API client with memory/reminder stores redirected to a temp dir."""
    monkeypatch.setattr(main_module, "MEMORY_FILE", tmp_path / "memory.json")
    monkeypatch.setattr(
        reminder_engine, "REMINDER_FILE", tmp_path / "reminders.json"
    )
    monkeypatch.delenv("FRIDAY_API_TOKEN", raising=False)
    with TestClient(main_module.app) as test_client:
        yield test_client


@pytest.fixture()
def fake_provider(monkeypatch):
    chat = AsyncMock(return_value="model reply")
    monkeypatch.setattr(main_module.provider, "chat", chat)
    return chat
