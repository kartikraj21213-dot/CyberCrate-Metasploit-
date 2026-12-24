"""CyberCrate Windows Driver Inventory Auditor."""

import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path


MODULE_INFO = {
    "name": "windows_driver_inventory_auditor",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Inventories installed Windows device drivers.",
    "tags": ["windows", "drivers", "inventory", "audit", "defensive"]
}


def run(args=None):
    print("\n===== WINDOWS DRIVER INVENTORY AUDITOR =====")

    if platform.system() != "Windows":
        print("This module currently supports Windows only.")
        return

    command = (
        "Get-CimInstance Win32_PnPSignedDriver -ErrorAction Stop | "
        "Select-Object -First 100 DeviceName, DeviceClass, "
        "Manufacturer, DriverVersion, DriverDate, "
        "IsSigned, InfName | ConvertTo-Json -Depth 4 -Compress"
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
            print("Driver inventory unavailable.")
            if result.stderr.strip():
                print(result.stderr.strip())
            return

        drivers = json.loads(result.stdout)

        if isinstance(drivers, dict):
            drivers = [drivers]

        print(f"\nDriver records inspected: {len(drivers)}")

        unsigned_count = 0

        for driver in drivers:
            signed = driver.get("IsSigned")
            if signed is False:
                unsigned_count += 1

            print(f"\nDevice: {driver.get('DeviceName') or 'Unknown'}")
            print(f"Class: {driver.get('DeviceClass') or 'Unknown'}")
            print(f"Manufacturer: {driver.get('Manufacturer') or 'Unknown'}")
            print(f"Version: {driver.get('DriverVersion') or 'Unknown'}")
            print(f"Driver date: {driver.get('DriverDate') or 'Unknown'}")
            print(f"Digitally signed: {signed if signed is not None else 'Unknown'}")

        project_root = Path(__file__).resolve().parents[2]
        report_dir = project_root / "reports"
        report_dir.mkdir(parents=True, exist_ok=True)

        report = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "records_inspected": len(drivers),
            "unsigned_records": unsigned_count,
            "drivers": drivers,
            "limitations": (
                "This is a limited inventory of up to 100 signed-driver records. "
                "An unsigned record alone does not establish that a driver is malicious."
            )
        }

        report_file = report_dir / "driver_inventory_audit.json"
        report_file.write_text(
            json.dumps(report, indent=4, default=str),
            encoding="utf-8"
        )

        print("\n===== DRIVER AUDIT SUMMARY =====")
        print(f"Records inspected: {len(drivers)}")
        print(f"Unsigned records: {unsigned_count}")
        print(f"Report saved: {report_file}")

    except subprocess.TimeoutExpired:
        print("Driver inventory timed out.")
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Driver audit failed: {error}")

    print("\n===== DRIVER AUDIT COMPLETE =====")
    print("No drivers or device settings were modified.")
