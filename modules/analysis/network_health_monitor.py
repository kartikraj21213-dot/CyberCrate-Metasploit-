"""CyberCrate read-only network health monitor."""

import platform
import subprocess


MODULE_INFO = {
    "name": "network_health_monitor",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Displays local network configuration and connectivity health.",
    "tags": ["network", "monitoring", "dns", "connectivity", "defensive"]
}


def run(args=None):
    print("\n===== CYBERCRATE NETWORK HEALTH MONITOR =====")

    if platform.system() != "Windows":
        print("This module currently supports Windows only.")
        return

    checks = [
        (
            "ACTIVE NETWORK ADAPTERS",
            "Get-NetAdapter | Where-Object Status -eq 'Up' | "
            "Select-Object Name, InterfaceDescription, Status | Format-Table -AutoSize"
        ),
        (
            "IP CONFIGURATION",
            "Get-NetIPConfiguration | "
            "Select-Object InterfaceAlias, IPv4Address, IPv4DefaultGateway | Format-List"
        ),
        (
            "DNS CONFIGURATION",
            "Get-DnsClientServerAddress -AddressFamily IPv4 | "
            "Select-Object InterfaceAlias, ServerAddresses | Format-List"
        ),
        (
            "DEFAULT GATEWAY CHECK",
            "$g = Get-NetRoute -DestinationPrefix '0.0.0.0/0' "
            "-ErrorAction SilentlyContinue | Select-Object -First 1; "
            "if ($g) { Test-Connection -ComputerName $g.NextHop "
            "-Count 1 -Quiet -ErrorAction SilentlyContinue } "
            "else { 'No default gateway found' }"
        ),
        (
            "INTERNET CONNECTIVITY CHECK",
            "Test-NetConnection -ComputerName 'www.microsoft.com' "
            "-Port 443 -InformationLevel Quiet"
        )
    ]

    for title, command in checks:
        print(f"\n===== {title} =====")

        try:
            result = subprocess.run(
                ["powershell.exe", "-NoProfile", "-Command", command],
                capture_output=True,
                text=True,
                timeout=15,
                check=False
            )

            if result.stdout.strip():
                print(result.stdout.strip())
            elif result.stderr.strip():
                print(f"Information unavailable: {result.stderr.strip()}")
            else:
                print("No information returned.")

        except subprocess.TimeoutExpired:
            print("Check timed out.")
        except OSError as error:
            print(f"Check failed: {error}")

    print("\n===== NETWORK HEALTH CHECK COMPLETE =====")
    print("Only local configuration and basic connectivity were checked.")
