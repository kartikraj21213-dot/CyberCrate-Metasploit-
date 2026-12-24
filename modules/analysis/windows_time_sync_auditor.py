"""CyberCrate Windows Time Synchronization Auditor."""

import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path


MODULE_INFO = {
    "name": "windows_time_sync_auditor",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Audits Windows time service and synchronization information.",
    "tags": ["windows", "time", "synchronization", "audit", "defensive"]
}


def run(args=None):
    print("\n===== WINDOWS TIME SYNCHRONIZATION AUDITOR =====")

    if platform.system() != "Windows":
        print("This module currently supports Windows only.")
        return

    commands = {
        "service": (
            "Get-Service -Name W32Time -ErrorAction SilentlyContinue | "
            "Select-Object Name, Status, StartType"
        ),
        "configuration": "w32tm /query /configuration",
        "status": "w32tm /query /status",
        "source": "w32tm /query /source"
    }

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "system_time": datetime.now().astimezone().isoformat(),
        "checks": {}
    }

    for section, command in commands.items():
        print(f"\n===== {section.upper()} =====")

        try:
            result = subprocess.run(
                ["powershell.exe", "-NoProfile", "-Command", command],
                capture_output=True,
                text=True,
                timeout=20,
                check=False
            )

            output = result.stdout.strip()
            error = result.stderr.strip()

            if section == "service" and output:
                try:
                    details = json.loads(output)
                except json.JSONDecodeError:
                    details = output
            else:
                details = output

            if isinstance(details, str):
                for line in details.splitlines():
                    print(line)
            else:
                print(json.dumps(details, indent=2, default=str))

            report["checks"][section] = {
                "status": "available" if result.returncode == 0 else "limited",
                "exit_code": result.returncode,
                "details": details,
                "error": error or None
            }

        except subprocess.TimeoutExpired:
            print("Check timed out.")
            report["checks"][section] = {"status": "timeout"}
        except OSError as error:
            print(f"Check failed: {error}")
            report["checks"][section] = {
                "status": "error",
                "message": str(error)
            }

    project_root = Path(__file__).resolve().parents[2]
    report_dir = project_root / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)

    report_file = report_dir / "windows_time_sync_audit.json"
    report_file.write_text(
        json.dumps(report, indent=4, default=str),
        encoding="utf-8"
    )

    print("\n===== TIME AUDIT SUMMARY =====")
    print(f"Checks performed: {len(report['checks'])}")
    print(f"Report saved: {report_file}")
    print("No time or synchronization settings were modified.")
    print("\n===== AUDIT COMPLETE =====")
