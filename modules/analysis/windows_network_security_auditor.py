"""CyberCrate Windows Network Security Auditor."""

import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path


MODULE_INFO = {
    "name": "windows_network_security_auditor",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Audits local Windows network security configuration.",
    "tags": ["windows", "network", "security", "audit", "defensive"]
}


def run(args=None):
    print("\n===== WINDOWS NETWORK SECURITY AUDITOR =====")

    if platform.system() != "Windows":
        print("This module currently supports Windows only.")
        return

    commands = {
        "profiles": (
            "Get-NetConnectionProfile | "
            "Select-Object Name, InterfaceAlias, NetworkCategory, IPv4Connectivity"
        ),
        "firewall": (
            "Get-NetFirewallProfile | "
            "Select-Object Name, Enabled, DefaultInboundAction, DefaultOutboundAction"
        ),
        "dns": (
            "Get-DnsClientServerAddress | "
            "Where-Object {$_.ServerAddresses.Count -gt 0} | "
            "Select-Object InterfaceAlias, AddressFamily, ServerAddresses"
        ),
        "connections": (
            "Get-NetTCPConnection -State Established -ErrorAction SilentlyContinue | "
            "Select-Object -First 15 LocalAddress, LocalPort, RemoteAddress, RemotePort"
        )
    }

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "checks": {}
    }

    for section, command in commands.items():
        print(f"\n===== {section.upper()} =====")

        try:
            result = subprocess.run(
                [
                    "powershell.exe",
                    "-NoProfile",
                    "-Command",
                    f"@({command}) | ConvertTo-Json -Depth 4 -Compress"
                ],
                capture_output=True,
                text=True,
                timeout=25,
                check=False
            )

            if result.returncode != 0:
                print("Information unavailable.")
                report["checks"][section] = {
                    "status": "unavailable",
                    "details": []
                }
                continue

            output = result.stdout.strip()
            data = json.loads(output) if output else []

            if isinstance(data, dict):
                data = [data]

            print(f"Records found: {len(data)}")

            for item in data:
                print(json.dumps(item, indent=2, default=str))

            report["checks"][section] = {
                "status": "available",
                "count": len(data),
                "details": data
            }

        except (OSError, ValueError, json.JSONDecodeError,
                subprocess.TimeoutExpired) as error:
            print(f"Check failed: {error}")
            report["checks"][section] = {
                "status": "error",
                "message": str(error)
            }

    project_root = Path(__file__).resolve().parents[2]
    report_dir = project_root / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)

    report_file = report_dir / "network_security_audit.json"
    report_file.write_text(
        json.dumps(report, indent=4, default=str),
        encoding="utf-8"
    )

    print("\n===== AUDIT SUMMARY =====")
    print(f"Checks performed: {len(report['checks'])}")
    print(f"Report saved: {report_file}")
    print("No network or firewall settings were modified.")
    print("\n===== AUDIT COMPLETE =====")
