"""Read-only Windows security configuration audit."""

import platform
import subprocess


MODULE_INFO = {
    "name": "system_security_audit",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Checks basic Windows security configuration and provides recommendations.",
    "tags": ["windows", "security", "audit", "defensive"]
}


def run(args=None):
    print("\n===== CYBERCRATE SYSTEM SECURITY AUDIT =====")

    if platform.system() != "Windows":
        print("This module currently supports Windows only.")
        return

    checks = [
        (
            "Windows Firewall",
            [
                "powershell.exe",
                "-NoProfile",
                "-Command",
                "Get-NetFirewallProfile | Select-Object Name, Enabled | Format-Table -HideTableHeaders"
            ]
        ),
        (
            "Microsoft Defender",
            [
                "powershell.exe",
                "-NoProfile",
                "-Command",
                "Get-MpComputerStatus | Select-Object AntivirusEnabled, RealTimeProtectionEnabled | Format-List"
            ]
        ),
        (
            "Windows Update Service",
            [
                "powershell.exe",
                "-NoProfile",
                "-Command",
                "Get-Service wuauserv | Select-Object Name, Status, StartType | Format-List"
            ]
        )
    ]

    for title, command in checks:
        print(f"\n--- {title} ---")

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=15,
                check=False
            )

            if result.returncode == 0 and result.stdout.strip():
                print(result.stdout.strip())
            else:
                print("Information unavailable.")
                if result.stderr.strip():
                    print(result.stderr.strip()[:300])

        except subprocess.TimeoutExpired:
            print("Check timed out.")
        except OSError as error:
            print(f"Could not execute check: {error}")

    print("\n===== AUDIT COMPLETE =====")
    print("Review the results and follow Windows security recommendations.")
