"""CyberCrate Installed Software Auditor."""

import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path


MODULE_INFO = {
    "name": "installed_software_auditor",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Inventories installed Windows applications and exports a report.",
    "tags": ["windows", "software", "inventory", "audit", "defensive"]
}


def run(args=None):
    print("\n===== CYBERCRATE INSTALLED SOFTWARE AUDITOR =====")

    if platform.system() != "Windows":
        print("This module currently supports Windows only.")
        return

    command = (
        "$paths = @("
        "'HKLM:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*',"
        "'HKLM:\\Software\\WOW6432Node\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*',"
        "'HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*'"
        "); "
        "$apps = foreach ($path in $paths) { "
        "Get-ItemProperty $path -ErrorAction SilentlyContinue | "
        "Where-Object { $_.DisplayName } | "
        "Select-Object @{N='Name';E={$_.DisplayName}}, "
        "@{N='Version';E={$_.DisplayVersion}}, "
        "@{N='Publisher';E={$_.Publisher}}, "
        "@{N='InstallDate';E={$_.InstallDate}} "
        "}; "
        "$apps = @($apps | Sort-Object Name -Unique); "
        "$apps | ConvertTo-Json -Depth 3 -Compress"
    )

    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", command],
            capture_output=True,
            text=True,
            timeout=40,
            check=False
        )

        if result.returncode != 0 or not result.stdout.strip():
            print("Installed software information unavailable.")
            return

        applications = json.loads(result.stdout)

        if isinstance(applications, dict):
            applications = [applications]

        print(f"\nInstalled applications found: {len(applications)}")

        for app in applications[:30]:
            print(
                f"\nName      : {app.get('Name') or 'Unknown'}"
                f"\nVersion   : {app.get('Version') or 'Unknown'}"
                f"\nPublisher : {app.get('Publisher') or 'Unknown'}"
                f"\nInstall date: {app.get('InstallDate') or 'Unknown'}"
            )

        missing_publishers = sum(
            1 for app in applications
            if not app.get("Publisher")
        )

        project_root = Path(__file__).resolve().parents[2]
        report_dir = project_root / "reports"
        report_dir.mkdir(parents=True, exist_ok=True)

        report = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "total_applications": len(applications),
            "missing_publisher_count": missing_publishers,
            "applications": applications
        }

        report_file = report_dir / "installed_software_inventory.json"
        report_file.write_text(
            json.dumps(report, indent=4),
            encoding="utf-8"
        )

        print("\n===== INVENTORY SUMMARY =====")
        print(f"Total applications : {len(applications)}")
        print(f"Missing publishers : {missing_publishers}")
        print(f"Report saved       : {report_file}")

    except subprocess.TimeoutExpired:
        print("Software inventory request timed out.")
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Software audit failed: {error}")

    print("\n===== SOFTWARE AUDIT COMPLETE =====")
    print("No installed applications were modified.")
