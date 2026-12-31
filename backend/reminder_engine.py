"""Persistent reminders (legacy ``reminders.json`` format).

Robustness fixes over the original implementation:
- corrupt files are quarantined and the store restarts empty instead of
  500-ing every request (see backend/json_store.py);
- records are normalised on read (missing ``completed``/``notified`` keys
  no longer raise KeyError);
- read-modify-write cycles hold a lock and writes are atomic;
- snooze (reschedule + clear the notified flag) and list APIs added.
"""

import threading
from datetime import datetime, timedelta
from pathlib import Path
from uuid import uuid4

from backend.json_store import load_json, save_json

REMINDER_FILE = Path(__file__).with_name("reminders.json")
_LOCK = threading.Lock()


def _normalize(data) -> list:
    if not isinstance(data, list):
        return []
    reminders = []
    for item in data:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            continue
        reminders.append(
            {
                "id": item["id"],
                "task": str(item.get("task", "")),
                "time": str(item.get("time", "23:59")),
                "date": str(item.get("date") or datetime.now().date().isoformat()),
                "created_at": str(item.get("created_at", "")),
                "completed": bool(item.get("completed", False)),
                "notified": bool(item.get("notified", False)),
            }
        )
    return reminders


def load_reminders():
    return _normalize(load_json(REMINDER_FILE, []))


def save_reminders(reminders):
    save_json(REMINDER_FILE, reminders)


def add_reminder(task, reminder_time, reminder_date=None):
    with _LOCK:
        reminders = load_reminders()
        reminder = {
            "id": str(uuid4()),
            "task": task,
            "time": reminder_time,
            "date": reminder_date or datetime.now().date().isoformat(),
            "created_at": datetime.now().isoformat(),
            "completed": False,
            "notified": False,
        }
        reminders.append(reminder)
        save_reminders(reminders)
        return reminder


def get_reminders():
    return [r for r in load_reminders() if not r["completed"]]


def _pending(reminders):
    return [r for r in reminders if not r["completed"]]


def complete_reminder(number):
    with _LOCK:
        reminders = load_reminders()
        pending = _pending(reminders)
        if not 1 <= number <= len(pending):
            return None
        reminder = pending[number - 1]
        reminder["completed"] = True
        save_reminders(reminders)
        return reminder


def cancel_reminder(number):
    with _LOCK:
        reminders = load_reminders()
        pending = _pending(reminders)
        if not 1 <= number <= len(pending):
            return None
        reminder = pending[number - 1]
        reminders = [r for r in reminders if r["id"] != reminder["id"]]
        save_reminders(reminders)
        return reminder


def snooze_reminder(reminder_id, minutes=10):
    """Reschedule a reminder N minutes from now and clear its notified flag."""
    minutes = max(1, min(1440, int(minutes)))
    with _LOCK:
        reminders = load_reminders()
        for reminder in reminders:
            if reminder["id"] == reminder_id:
                target = datetime.now() + timedelta(minutes=minutes)
                reminder["date"] = target.date().isoformat()
                reminder["time"] = target.strftime("%H:%M")
                reminder["notified"] = False
                reminder["completed"] = False
                save_reminders(reminders)
                return reminder
        return None


def get_due_reminders():
    now = datetime.now()
    due = []
    for reminder in load_reminders():
        if reminder.get("completed") or reminder.get("notified"):
            continue
        try:
            scheduled = datetime.fromisoformat(
                f"{reminder['date']}T{reminder['time']}"
            )
        except ValueError:
            continue
        if scheduled <= now:
            due.append(reminder)
    return due


def mark_reminder_notified(reminder_id):
    with _LOCK:
        reminders = load_reminders()
        for reminder in reminders:
            if reminder["id"] == reminder_id:
                reminder["notified"] = True
                save_reminders(reminders)
                return True
        return False
