"""Read-only local process health monitor."""

import subprocess
import platform


MODULE_INFO = {
    "name": "process_health_monitor",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Displays a read-only summary of local running processes.",
    "tags": ["process", "monitoring", "system", "defensive"]
}


def run(args=None):
    print("\n===== CYBERCRATE PROCESS HEALTH MONITOR =====")

    if platform.system() != "Windows":
        print("This module currently supports Windows only.")
        return

    command = [
        "powershell.exe",
        "-NoProfile",
        "-Command",
        (
            "Get-Process | "
            "Sort-Object CPU -Descending | "
            "Select-Object -First 15 "
            "ProcessName, Id, CPU, "
            "@{Name='MemoryMB';Expression={[math]::Round($_.WorkingSet64 / 1MB, 2)}} "
            "| Format-Table -AutoSize"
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
            print(result.stdout)
        else:
            print("Process information unavailable.")

        count_command = [
            "powershell.exe",
            "-NoProfile",
            "-Command",
            "(Get-Process).Count"
        ]

        count_result = subprocess.run(
            count_command,
            capture_output=True,
            text=True,
            timeout=15,
            check=False
        )

        if count_result.returncode == 0:
            print(f"\nTotal running processes: {count_result.stdout.strip()}")

    except subprocess.TimeoutExpired:
        print("Process monitoring request timed out.")
    except OSError as error:
        print(f"Monitoring error: {error}")

    print("\n===== PROCESS MONITORING COMPLETE =====")
    print("This module does not modify or terminate processes.")
