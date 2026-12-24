"""CyberCrate Windows USB Device Auditor."""

import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path


MODULE_INFO = {
    "name": "windows_usb_device_auditor",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Inventories detected Windows USB devices.",
    "tags": ["windows", "usb", "devices", "inventory", "defensive"]
}


def run(args=None):
    print("\n===== WINDOWS USB DEVICE AUDITOR =====")

    if platform.system() != "Windows":
        print("This module currently supports Windows only.")
        return

    command = (
        "$devices = @(Get-PnpDevice -PresentOnly -ErrorAction Stop | "
        "Where-Object {$_.InstanceId -like 'USB*' -or "
        "$_.InstanceId -like 'USBSTOR*'} | "
        "Select-Object -First 150 Class, FriendlyName, Manufacturer, "
        "Status, InstanceId); "
        "$storage = @(Get-CimInstance Win32_DiskDrive "
        "-ErrorAction SilentlyContinue | "
        "Where-Object {$_.InterfaceType -eq 'USB'} | "
        "Select-Object Model, Manufacturer, InterfaceType, Size, Status); "
        "[PSCustomObject]@{Devices=$devices; Storage=$storage} | "
        "ConvertTo-Json -Depth 4 -Compress"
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
            print("USB device information unavailable.")
            if result.stderr.strip():
                print(result.stderr.strip())
            return

        data = json.loads(result.stdout)
        devices = data.get("Devices") or []
        storage = data.get("Storage") or []

        if isinstance(devices, dict):
            devices = [devices]
        if isinstance(storage, dict):
            storage = [storage]

        print(f"\nUSB devices found: {len(devices)}")

        for device in devices:
            print(f"\nDevice: {device.get('FriendlyName') or 'Unknown'}")
            print(f"Class: {device.get('Class') or 'Unknown'}")
            print(f"Manufacturer: {device.get('Manufacturer') or 'Unknown'}")
            print(f"Status: {device.get('Status') or 'Unknown'}")

        print(f"\nUSB storage devices found: {len(storage)}")

        for item in storage:
            size = item.get("Size")
            size_gb = round(size / (1024 ** 3), 2) if isinstance(size, (int, float)) else None
            print(f"\nModel: {item.get('Model') or 'Unknown'}")
            print(f"Manufacturer: {item.get('Manufacturer') or 'Unknown'}")
            print(f"Capacity (GB): {size_gb if size_gb is not None else 'Unknown'}")
            print(f"Status: {item.get('Status') or 'Unknown'}")

        project_root = Path(__file__).resolve().parents[2]
        report_dir = project_root / "reports"
        report_dir.mkdir(parents=True, exist_ok=True)

        report = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "usb_device_count": len(devices),
            "usb_storage_count": len(storage),
            "devices": devices,
            "storage_devices": storage,
            "limitations": (
                "This inventory depends on Windows device enumeration and "
                "driver availability. It does not establish whether a device is trusted."
            )
        }

        report_file = report_dir / "usb_device_audit.json"
        report_file.write_text(
            json.dumps(report, indent=4, default=str),
            encoding="utf-8"
        )

        print("\n===== USB AUDIT SUMMARY =====")
        print(f"USB devices: {len(devices)}")
        print(f"USB storage devices: {len(storage)}")
        print(f"Report saved: {report_file}")

    except subprocess.TimeoutExpired:
        print("USB audit timed out.")
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"USB audit failed: {error}")

    print("\n===== USB AUDIT COMPLETE =====")
    print("No USB devices or system settings were modified.")
