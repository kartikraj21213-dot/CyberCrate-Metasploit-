"""Read-only local network configuration audit."""

import platform
import subprocess


MODULE_INFO = {
    "name": "network_configuration_audit",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Displays local network adapter, IP, gateway and DNS configuration.",
    "tags": ["network", "configuration", "audit", "defensive"]
}


def run(args=None):
    print("\n===== CYBERCRATE NETWORK CONFIGURATION AUDIT =====")

    if platform.system() != "Windows":
        print("This module currently supports Windows only.")
        return

    checks = [
        ("Network Adapters", ["ipconfig", "/all"]),
        ("Default Gateway", [
            "powershell.exe", "-NoProfile", "-Command",
            "Get-NetRoute -DestinationPrefix '0.0.0.0/0' | "
            "Select-Object InterfaceAlias, NextHop, RouteMetric | Format-Table -AutoSize"
        ]),
        ("DNS Configuration", [
            "powershell.exe", "-NoProfile", "-Command",
            "Get-DnsClientServerAddress | "
            "Select-Object InterfaceAlias, ServerAddresses | Format-Table -Wrap"
        ]),
        ("Network Connection Summary", [
            "powershell.exe", "-NoProfile", "-Command",
            "Get-NetConnectionProfile | "
            "Select-Object InterfaceAlias, NetworkCategory, IPv4Connectivity, IPv6Connectivity | Format-Table -AutoSize"
        ])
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
                print(result.stdout.strip()[:5000])
            else:
                print("Information unavailable.")

        except subprocess.TimeoutExpired:
            print("Check timed out.")
        except OSError as error:
            print(f"Could not execute check: {error}")

    print("\n===== NETWORK AUDIT COMPLETE =====")
    print("This report contains local configuration information only.")
