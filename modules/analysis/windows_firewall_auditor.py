"""CyberCrate Windows Firewall Configuration Auditor."""

import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path


MODULE_INFO = {
    "name": "windows_firewall_auditor",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Audits Windows Firewall profile configuration.",
    "tags": ["windows", "firewall", "audit", "defensive"]
}


def run(args=None):
    print("\n===== CYBERCRATE WINDOWS FIREWALL AUDITOR =====")

    if platform.system() != "Windows":
        print("This module currently supports Windows only.")
        return

    command = (
        "$profiles = @(Get-NetFirewallProfile -ErrorAction Stop | "
        "Select-Object Name, Enabled, DefaultInboundAction, "
        "DefaultOutboundAction, NotifyOnListen, "
        "AllowInboundRules, AllowLocalFirewallRules); "
        "$profiles | ConvertTo-Json -Depth 3 -Compress"
    )

    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", command],
            capture_output=True,
            text=True,
            timeout=25,
            check=False
        )

        if result.returncode != 0:
            print("Firewall configuration unavailable.")
            if result.stderr.strip():
                print(result.stderr.strip())
            return

        output = result.stdout.strip()
        profiles = json.loads(output) if output else []

        if isinstance(profiles, dict):
            profiles = [profiles]

        print(f"\nFirewall profiles found: {len(profiles)}")

        for profile in profiles:
            print(f"\nProfile: {profile.get('Name', 'Unknown')}")
            print(f"Enabled: {profile.get('Enabled', 'Unknown')}")
            print(
                "Inbound policy: "
                f"{profile.get('DefaultInboundAction', 'Unknown')}"
            )
            print(
                "Outbound policy: "
                f"{profile.get('DefaultOutboundAction', 'Unknown')}"
            )
            print(
                "Notifications enabled: "
                f"{profile.get('NotifyOnListen', 'Unknown')}"
            )

        disabled_count = sum(
            1 for profile in profiles
            if profile.get("Enabled") is False
        )

        project_root = Path(__file__).resolve().parents[2]
        report_dir = project_root / "reports"
        report_dir.mkdir(parents=True, exist_ok=True)

        report = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "total_profiles": len(profiles),
            "disabled_profiles": disabled_count,
            "profiles": profiles
        }

        report_file = report_dir / "firewall_audit.json"
        report_file.write_text(
            json.dumps(report, indent=4, default=str),
            encoding="utf-8"
        )

        print("\n===== FIREWALL SUMMARY =====")
        print(f"Total profiles: {len(profiles)}")
        print(f"Disabled profiles: {disabled_count}")
        print(f"Report saved: {report_file}")

    except subprocess.TimeoutExpired:
        print("Firewall audit timed out.")
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Firewall audit failed: {error}")

    print("\n===== FIREWALL AUDIT COMPLETE =====")
    print("No firewall configuration was modified.")
