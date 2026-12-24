"""CyberCrate Windows Disk Health Auditor."""

import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path


MODULE_INFO = {
    "name": "windows_disk_health_auditor",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Reviews Windows physical disk status and health indicators.",
    "tags": ["windows", "disk", "storage", "health", "audit"]
}


def run(args=None):
    print("\n===== WINDOWS DISK HEALTH AUDITOR =====")

    if platform.system() != "Windows":
        print("This module currently supports Windows only.")
        return

    command = (
        "$disks = @(Get-PhysicalDisk -ErrorAction Stop | "
        "Select-Object FriendlyName, MediaType, BusType, "
        "HealthStatus, OperationalStatus, Size); "
        "$reliability = @(Get-PhysicalDisk -ErrorAction SilentlyContinue | "
        "Get-StorageReliabilityCounter -ErrorAction SilentlyContinue | "
        "Select-Object Temperature, Wear, PowerOnHours); "
        "[PSCustomObject]@{Disks=$disks; Reliability=$reliability} | "
        "ConvertTo-Json -Depth 4 -Compress"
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
            print("Physical disk information unavailable.")
            if result.stderr.strip():
                print(result.stderr.strip())
            return

        data = json.loads(result.stdout)
        disks = data.get("Disks") or []
        reliability = data.get("Reliability") or []

        if isinstance(disks, dict):
            disks = [disks]
        if isinstance(reliability, dict):
            reliability = [reliability]

        print(f"\nPhysical disks found: {len(disks)}")

        for disk in disks:
            size_gb = disk.get("Size")
            if isinstance(size_gb, (int, float)):
                size_gb = round(size_gb / (1024 ** 3), 2)

            print(f"\nDisk: {disk.get('FriendlyName', 'Unknown')}")
            print(f"Media type: {disk.get('MediaType', 'Unknown')}")
            print(f"Bus type: {disk.get('BusType', 'Unknown')}")
            print(f"Health status: {disk.get('HealthStatus', 'Unknown')}")
            print(f"Operational status: {disk.get('OperationalStatus', 'Unknown')}")
            print(f"Capacity (GB): {size_gb if size_gb is not None else 'Unknown'}")

        print(f"\nReliability records available: {len(reliability)}")

        project_root = Path(__file__).resolve().parents[2]
        report_dir = project_root / "reports"
        report_dir.mkdir(parents=True, exist_ok=True)

        report = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "disk_count": len(disks),
            "disks": disks,
            "reliability_information": reliability,
            "limitations": (
                "Health indicators depend on hardware and Windows driver support. "
                "This report is not a complete hardware diagnostic."
            )
        }

        report_file = report_dir / "disk_health_audit.json"
        report_file.write_text(
            json.dumps(report, indent=4, default=str),
            encoding="utf-8"
        )

        print("\n===== DISK AUDIT SUMMARY =====")
        print(f"Disks inspected: {len(disks)}")
        print(f"Report saved: {report_file}")

    except subprocess.TimeoutExpired:
        print("Disk health audit timed out.")
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Disk audit failed: {error}")

    print("\n===== DISK AUDIT COMPLETE =====")
    print("No disk settings or data were modified.")
