import json
from pathlib import Path
from datetime import datetime
from uuid import uuid4

REMINDER_FILE = Path(__file__).with_name("reminders.json")


def load_reminders():
    if not REMINDER_FILE.exists():
        return []

    return json.loads(
        REMINDER_FILE.read_text(encoding="utf-8")
    )


def save_reminders(reminders):
    REMINDER_FILE.write_text(
        json.dumps(reminders, indent=4),
        encoding="utf-8"
    )


def add_reminder(task, reminder_time, reminder_date=None):
    reminders = load_reminders()

    reminder = {
        "id": str(uuid4()),
        "task": task,
        "time": reminder_time,
        "date": reminder_date or datetime.now().date().isoformat(),
        "created_at": datetime.now().isoformat(),
        "completed": False
    }

    reminders.append(reminder)
    save_reminders(reminders)

    return reminder


def get_reminders():
    return [
        reminder for reminder in load_reminders()
        if not reminder["completed"]
    ]
def complete_reminder(number):
    reminders = load_reminders()

    pending = [
        r for r in reminders
        if not r["completed"]
    ]

    if not 1 <= number <= len(pending):
        return None

    reminder = pending[number - 1]
    reminder["completed"] = True

    save_reminders(reminders)
    return reminder


def cancel_reminder(number):
    reminders = load_reminders()

    pending = [
        r for r in reminders
        if not r["completed"]
    ]

    if not 1 <= number <= len(pending):
        return None

    reminder = pending[number - 1]

    reminders = [
        r for r in reminders
        if r["id"] != reminder["id"]
    ]

    save_reminders(reminders)
    return reminder
def get_due_reminders():
    reminders = load_reminders()
    now = datetime.now()
    due_reminders = []

    for reminder in reminders:
        if reminder.get("completed"):
            continue

        if reminder.get("notified"):
            continue

        if not reminder.get("date"):
            continue

        try:
            scheduled_time = datetime.fromisoformat(
                f"{reminder['date']}T{reminder['time']}"
            )

            if scheduled_time <= now:
                due_reminders.append(reminder)

        except (ValueError, KeyError):
            continue

    return due_reminders


def mark_reminder_notified(reminder_id):
    reminders = load_reminders()

    for reminder in reminders:
        if reminder["id"] == reminder_id:
            reminder["notified"] = True
            save_reminders(reminders)
            return True

    return False