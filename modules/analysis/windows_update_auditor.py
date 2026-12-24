"""CyberCrate Windows Update Auditor."""

import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path


MODULE_INFO = {
    "name": "windows_update_auditor",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Reviews installed Windows updates and update service status.",
    "tags": ["windows", "updates", "audit", "maintenance", "defensive"]
}


def run(args=None):
    print("\n===== CYBERCRATE WINDOWS UPDATE AUDITOR =====")

    if platform.system() != "Windows":
        print("This module currently supports Windows only.")
        return

    command = (
        "$updates = @(Get-HotFix -ErrorAction SilentlyContinue | "
        "Sort-Object InstalledOn -Descending | Select-Object -First 20 "
        "HotFixID, Description, InstalledBy, InstalledOn); "
        "$service = Get-Service -Name wuauserv -ErrorAction SilentlyContinue; "
        "$result = [PSCustomObject]@{"
        "Updates=$updates;"
        "UpdateService=if ($service) { $service.Status.ToString() } else { 'Unavailable' }"
        "}; "
        "$result | ConvertTo-Json -Depth 4 -Compress"
    )

    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", command],
            capture_output=True,
            text=True,
            timeout=35,
            check=False
        )

        if result.returncode != 0 or not result.stdout.strip():
            print("Windows update information unavailable.")
            if result.stderr.strip():
                print(result.stderr.strip())
            return

        data = json.loads(result.stdout)
        updates = data.get("Updates") or []

        if isinstance(updates, dict):
            updates = [updates]

        print(f"\nUpdate service status: {data.get('UpdateService', 'Unknown')}")
        print(f"Recent updates found: {len(updates)}")

        for update in updates:
            print(f"\nKB ID: {update.get('HotFixID', 'Unknown')}")
            print(f"Description: {update.get('Description', 'Unknown')}")
            print(f"Installed on: {update.get('InstalledOn') or 'Unknown'}")

        project_root = Path(__file__).resolve().parents[2]
        report_dir = project_root / "reports"
        report_dir.mkdir(parents=True, exist_ok=True)

        report = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "update_service_status": data.get("UpdateService"),
            "recent_update_count": len(updates),
            "updates": updates
        }

        report_file = report_dir / "windows_update_inventory.json"
        report_file.write_text(
            json.dumps(report, indent=4, default=str),
            encoding="utf-8"
        )

        print("\n===== UPDATE SUMMARY =====")
        print(f"Updates listed: {len(updates)}")
        print(f"Report saved: {report_file}")

    except subprocess.TimeoutExpired:
        print("Windows update audit timed out.")
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Update audit failed: {error}")

    print("\n===== UPDATE AUDIT COMPLETE =====")
    print("No Windows updates or services were modified.")
