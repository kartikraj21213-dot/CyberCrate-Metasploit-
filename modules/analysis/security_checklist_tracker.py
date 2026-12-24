"""CyberCrate Security Checklist Tracker."""

import json
from pathlib import Path


MODULE_INFO = {
    "name": "security_checklist_tracker",
    "version": "1.1.0",
    "author": "CyberCrate",
    "description": "Tracks defensive security checklist progress locally.",
    "tags": ["checklist", "security", "tracking", "defensive"]
}

DEFAULT_ITEMS = [
    "Review operating system updates",
    "Review firewall configuration",
    "Review account security settings",
    "Verify backup availability",
    "Review application logs",
    "Check important file integrity",
    "Review installed software",
    "Verify security protection status"
]


def validate_checklist(data):
    if not isinstance(data, dict) or not data:
        return False

    return all(
        isinstance(item, str)
        and bool(item.strip())
        and type(completed) is bool
        for item, completed in data.items()
    )


def run(args=None):
    print("\n===== CYBERCRATE SECURITY CHECKLIST TRACKER =====")

    project_root = Path(__file__).resolve().parents[2]
    data_dir = project_root / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    checklist_file = data_dir / "security_checklist.json"

    if checklist_file.exists():
        try:
            checklist = json.loads(
                checklist_file.read_text(encoding="utf-8")
            )

            if not validate_checklist(checklist):
                print("Checklist data failed validation.")
                print("Existing file was not modified.")
                return

        except (OSError, ValueError, json.JSONDecodeError):
            print("Checklist file is invalid or unreadable.")
            print("Existing file was not modified.")
            return
    else:
        checklist = {item: False for item in DEFAULT_ITEMS}

    def save():
        temporary_file = checklist_file.with_suffix(".tmp")

        try:
            temporary_file.write_text(
                json.dumps(checklist, indent=4),
                encoding="utf-8"
            )
            temporary_file.replace(checklist_file)
        finally:
            if temporary_file.exists():
                temporary_file.unlink()

    args = args or []

    if not args or args[0].lower() in ("list", "show"):
        print("\n===== SECURITY CHECKLIST =====")

        for index, (item, completed) in enumerate(checklist.items(), 1):
            status = "DONE" if completed else "PENDING"
            print(f"{index}. [{status}] {item}")

        completed_count = sum(checklist.values())

        print(
            f"\nProgress: {completed_count}/{len(checklist)}"
        )
        print(f"Saved at: {checklist_file}")
        print("\nCommands:")
        print("  run security_checklist_tracker list")
        print("  run security_checklist_tracker done 1")
        print("  run security_checklist_tracker pending 1")
        return

    if len(args) != 2 or args[0].lower() not in ("done", "pending"):
        print("Usage: run security_checklist_tracker done 1")
        return

    try:
        index = int(args[1])
        items = list(checklist.keys())

        if index < 1 or index > len(items):
            print("Invalid checklist item number.")
            return

        checklist[items[index - 1]] = args[0].lower() == "done"
        save()

        print(f"Updated: {items[index - 1]}")
        print(f"Status: {'DONE' if checklist[items[index - 1]] else 'PENDING'}")

        completed_count = sum(checklist.values())
        print(f"Overall progress: {completed_count}/{len(checklist)}")

    except ValueError:
        print("Please provide a valid numeric checklist item.")
    except OSError as error:
        print(f"Could not save checklist: {error}")

    print("\n===== CHECKLIST TRACKER COMPLETE =====")
