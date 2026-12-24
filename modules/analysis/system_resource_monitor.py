"""CyberCrate read-only system resource monitor."""

import platform
import shutil
import subprocess
from pathlib import Path


MODULE_INFO = {
    "name": "system_resource_monitor",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Monitors CPU, memory, disk space and system uptime.",
    "tags": ["monitoring", "cpu", "memory", "disk", "defensive"]
}


def run(args=None):
    print("\n===== CYBERCRATE SYSTEM RESOURCE MONITOR =====")

    print(f"\nOperating system: {platform.system()} {platform.release()}")
    print(f"Processor       : {platform.processor() or 'Unavailable'}")
    print(f"CPU cores       : {__import__('os').cpu_count() or 'Unavailable'}")

    if platform.system() != "Windows":
        print("\nDetailed resource monitoring currently supports Windows.")
        return

    command = [
        "powershell.exe",
        "-NoProfile",
        "-Command",
        (
            "$os = Get-CimInstance Win32_OperatingSystem; "
            "$cpu = Get-CimInstance Win32_Processor | "
            "Measure-Object -Property LoadPercentage -Average; "
            "[PSCustomObject]@{"
            "RAMTotalGB=[math]::Round($os.TotalVisibleMemorySize/1MB,2);"
            "RAMFreeGB=[math]::Round($os.FreePhysicalMemory/1MB,2);"
            "RAMUsedPercent=[math]::Round((1-$os.FreePhysicalMemory/$os.TotalVisibleMemorySize)*100,1);"
            "CPUUsagePercent=$cpu.Average;"
            "LastBoot=$os.LastBootUpTime"
            "} | Format-List"
        )
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=20,
            check=False
        )

        if result.returncode == 0 and result.stdout.strip():
            print("\n===== CPU AND MEMORY =====")
            print(result.stdout)
        else:
            print("\nCPU and memory information unavailable.")

    except (OSError, subprocess.TimeoutExpired) as error:
        print(f"\nMonitoring error: {error}")

    print("\n===== DISK SPACE =====")

    project_root = Path(__file__).resolve().parents[2]

    try:
        total, used, free = shutil.disk_usage(project_root)

        gb = 1024 ** 3

        print(f"Total: {total / gb:.2f} GB")
        print(f"Used : {used / gb:.2f} GB")
        print(f"Free : {free / gb:.2f} GB")

    except OSError as error:
        print(f"Disk information unavailable: {error}")

    print("\n===== RESOURCE MONITORING COMPLETE =====")
    print("Monitoring is read-only; no system settings are changed.")
