"""CyberCrate Windows Battery Health Auditor."""

import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path


MODULE_INFO = {
    "name": "windows_battery_health_auditor",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Inspects Windows laptop battery health information.",
    "tags": ["windows", "battery", "laptop", "health", "audit"]
}


def run(args=None):
    print("\n===== WINDOWS BATTERY HEALTH AUDITOR =====")

    if platform.system() != "Windows":
        print("This module currently supports Windows only.")
        return

    command = (
        "$battery = @(Get-CimInstance Win32_Battery -ErrorAction SilentlyContinue | "
        "Select-Object Name, Manufacturer, Chemistry, BatteryStatus, "
        "EstimatedChargeRemaining, DesignVoltage); "
        "$static = @(Get-CimInstance -Namespace root/wmi "
        "-ClassName BatteryStaticData -ErrorAction SilentlyContinue | "
        "Select-Object InstanceName, DesignedCapacity); "
        "$full = @(Get-CimInstance -Namespace root/wmi "
        "-ClassName BatteryFullChargedCapacity -ErrorAction SilentlyContinue | "
        "Select-Object InstanceName, FullChargedCapacity); "
        "[PSCustomObject]@{Battery=$battery; Static=$static; Full=$full} | "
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
            print("Battery information unavailable.")
            if result.stderr.strip():
                print(result.stderr.strip())
            return

        data = json.loads(result.stdout)
        battery = data.get("Battery") or []
        static = data.get("Static") or []
        full = data.get("Full") or []

        if isinstance(battery, dict):
            battery = [battery]
        if isinstance(static, dict):
            static = [static]
        if isinstance(full, dict):
            full = [full]

        print(f"\nBattery devices found: {len(battery)}")

        for item in battery:
            print(f"\nName: {item.get('Name', 'Unknown')}")
            print(f"Manufacturer: {item.get('Manufacturer', 'Unknown')}")
            print(f"Chemistry: {item.get('Chemistry', 'Unknown')}")
            print(f"Charge remaining: {item.get('EstimatedChargeRemaining', 'Unknown')}%")

        wear_results = []
        for design_item in static:
            instance = design_item.get("InstanceName")
            design_capacity = design_item.get("DesignedCapacity")

            matching_full = next(
                (
                    item for item in full
                    if item.get("InstanceName") == instance
                ),
                None
            )

            full_capacity = (
                matching_full.get("FullChargedCapacity")
                if matching_full else None
            )

            wear = None
            if (
                isinstance(design_capacity, (int, float))
                and isinstance(full_capacity, (int, float))
                and design_capacity > 0
            ):
                wear = round(
                    (1 - full_capacity / design_capacity) * 100, 2
                )

            wear_results.append({
                "instance": instance,
                "design_capacity_mwh": design_capacity,
                "full_charge_capacity_mwh": full_capacity,
                "estimated_capacity_difference_percent": wear
            })

            print(f"\nDesign capacity: {design_capacity or 'Unavailable'} mWh")
            print(f"Full-charge capacity: {full_capacity or 'Unavailable'} mWh")
            print(f"Estimated capacity difference: {wear if wear is not None else 'Unavailable'}%")

        project_root = Path(__file__).resolve().parents[2]
        report_dir = project_root / "reports"
        report_dir.mkdir(parents=True, exist_ok=True)

        report = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "battery_devices": battery,
            "capacity_information": wear_results,
            "limitations": (
                "Battery capacity information depends on hardware and driver support. "
                "Capacity difference is an estimate, not a complete battery diagnosis."
            )
        }

        report_file = report_dir / "battery_health_audit.json"
        report_file.write_text(
            json.dumps(report, indent=4, default=str),
            encoding="utf-8"
        )

        print("\n===== BATTERY AUDIT SUMMARY =====")
        print(f"Battery devices: {len(battery)}")
        print(f"Report saved: {report_file}")

    except subprocess.TimeoutExpired:
        print("Battery audit timed out.")
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Battery audit failed: {error}")

    print("\n===== BATTERY AUDIT COMPLETE =====")
    print("No battery settings were modified.")
