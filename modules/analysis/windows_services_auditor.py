"""CyberCrate Windows Services Auditor."""

import platform
import subprocess


MODULE_INFO = {
    "name": "windows_services_auditor",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Audits Windows service states and startup configuration.",
    "tags": ["windows", "services", "audit", "monitoring", "defensive"]
}


def run(args=None):
    print("\n===== CYBERCRATE WINDOWS SERVICES AUDITOR =====")

    if platform.system() != "Windows":
        print("This module currently supports Windows only.")
        return

    command = (
        "$services = Get-CimInstance Win32_Service; "
        "Write-Output '===== SERVICE SUMMARY ====='; "
        "Write-Output ('Total services: ' + $services.Count); "
        "Write-Output ('Running: ' + @($services | Where-Object State -eq 'Running').Count); "
        "Write-Output ('Stopped: ' + @($services | Where-Object State -eq 'Stopped').Count); "
        "Write-Output ('Disabled: ' + @($services | Where-Object StartMode -eq 'Disabled').Count); "
        "Write-Output ''; "
        "Write-Output '===== STOPPED AUTOMATIC SERVICES ====='; "
        "$services | Where-Object { $_.State -eq 'Stopped' -and $_.StartMode -eq 'Auto' } | "
        "Select-Object -First 15 Name, DisplayName, State, StartMode | Format-Table -AutoSize; "
        "Write-Output ''; "
        "Write-Output '===== DISABLED SERVICES ====='; "
        "$services | Where-Object StartMode -eq 'Disabled' | "
        "Select-Object -First 15 Name, DisplayName, State, StartMode | Format-Table -AutoSize"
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
            print("Service information unavailable.")

        if result.stderr.strip():
            print("\nWarnings:")
            print(result.stderr.strip())

    except subprocess.TimeoutExpired:
        print("Service audit timed out.")
    except OSError as error:
        print(f"Service audit failed: {error}")

    print("\n===== SERVICES AUDIT COMPLETE =====")
    print("No Windows service configuration was modified.")
