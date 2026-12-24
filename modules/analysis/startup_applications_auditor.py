"""CyberCrate Windows Startup Applications Auditor."""

import platform
import subprocess


MODULE_INFO = {
    "name": "startup_applications_auditor",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Inventories Windows startup applications for defensive review.",
    "tags": ["windows", "startup", "audit", "applications", "defensive"]
}


def run(args=None):
    print("\n===== CYBERCRATE STARTUP APPLICATIONS AUDITOR =====")

    if platform.system() != "Windows":
        print("This module currently supports Windows only.")
        return

    command = (
        "$items = Get-CimInstance Win32_StartupCommand; "
        "Write-Output '===== STARTUP SUMMARY ====='; "
        "Write-Output ('Total startup entries: ' + @($items).Count); "
        "Write-Output ''; "
        "Write-Output '===== STARTUP INVENTORY ====='; "
        "$items | Select-Object Name, Command, Location, User | "
        "Format-List; "
        "Write-Output ''; "
        "Write-Output '===== ENTRIES WITH EMPTY COMMANDS ====='; "
        "$items | Where-Object { [string]::IsNullOrWhiteSpace($_.Command) } | "
        "Select-Object Name, Location, User | Format-Table -AutoSize"
    )

    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", command],
            capture_output=True,
            text=True,
            timeout=30,
            check=False
        )

        if result.stdout.strip():
            print(result.stdout)
        else:
            print("Startup information unavailable.")

        if result.stderr.strip():
            print("\nWarnings:")
            print(result.stderr.strip())

    except subprocess.TimeoutExpired:
        print("Startup audit timed out.")
    except OSError as error:
        print(f"Startup audit failed: {error}")

    print("\n===== STARTUP AUDIT COMPLETE =====")
    print("No startup applications or registry entries were modified.")
