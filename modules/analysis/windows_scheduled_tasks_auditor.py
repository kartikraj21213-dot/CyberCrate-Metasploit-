"""CyberCrate Windows Scheduled Tasks Auditor."""

import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path


MODULE_INFO = {
    "name": "windows_scheduled_tasks_auditor",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Inventories Windows scheduled task configuration.",
    "tags": ["windows", "scheduled-tasks", "inventory", "audit", "defensive"]
}


def run(args=None):
    print("\n===== WINDOWS SCHEDULED TASKS AUDITOR =====")

    if platform.system() != "Windows":
        print("This module currently supports Windows only.")
        return

    command = (
        "Get-ScheduledTask -ErrorAction Stop | "
        "Select-Object -First 200 TaskName, TaskPath, State, Author, Description | "
        "ConvertTo-Json -Depth 4 -Compress"
    )

    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", command],
            capture_output=True,
            text=True,
            timeout=45,
            check=False
        )

        if result.returncode != 0 or not result.stdout.strip():
            print("Scheduled task information unavailable.")
            if result.stderr.strip():
                print(result.stderr.strip())
            return

        tasks = json.loads(result.stdout)

        if isinstance(tasks, dict):
            tasks = [tasks]

        disabled_count = sum(
            1 for task in tasks
            if str(task.get("State", "")).lower() == "disabled"
        )

        print(f"\nTasks inspected: {len(tasks)}")

        for task in tasks:
            print(f"\nTask: {task.get('TaskName', 'Unknown')}")
            print(f"Path: {task.get('TaskPath', 'Unknown')}")
            print(f"State: {task.get('State', 'Unknown')}")
            print(f"Author: {task.get('Author') or 'Unavailable'}")

        project_root = Path(__file__).resolve().parents[2]
        report_dir = project_root / "reports"
        report_dir.mkdir(parents=True, exist_ok=True)

        report = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "tasks_inspected": len(tasks),
            "disabled_tasks": disabled_count,
            "tasks": tasks,
            "limitations": (
                "Inventory is limited to the first 200 registered tasks. "
                "A disabled task is not automatically a security issue."
            )
        }

        report_file = report_dir / "scheduled_tasks_audit.json"
        report_file.write_text(
            json.dumps(report, indent=4, default=str),
            encoding="utf-8"
        )

        print("\n===== SCHEDULED TASK AUDIT SUMMARY =====")
        print(f"Tasks inspected: {len(tasks)}")
        print(f"Disabled tasks: {disabled_count}")
        print(f"Report saved: {report_file}")

    except subprocess.TimeoutExpired:
        print("Scheduled task audit timed out.")
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Scheduled task audit failed: {error}")

    print("\n===== AUDIT COMPLETE =====")
    print("No scheduled tasks were modified.")
