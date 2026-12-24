"""CyberCrate Windows User Account Auditor."""

import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path


MODULE_INFO = {
    "name": "windows_user_account_auditor",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Reviews local Windows account status for defensive auditing.",
    "tags": ["windows", "accounts", "audit", "defensive"]
}


def run(args=None):
    print("\n===== CYBERCRATE WINDOWS USER ACCOUNT AUDITOR =====")

    if platform.system() != "Windows":
        print("This module currently supports Windows only.")
        return

    command = (
        "$accounts = @(Get-LocalUser -ErrorAction Stop | "
        "Select-Object Name, Enabled, Description, LastLogon, "
        "PasswordRequired, PasswordExpires); "
        "$accounts | ConvertTo-Json -Depth 3 -Compress"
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
            print("Local account information unavailable.")
            if result.stderr.strip():
                print(result.stderr.strip())
            return

        output = result.stdout.strip()
        accounts = json.loads(output) if output else []

        if isinstance(accounts, dict):
            accounts = [accounts]

        print(f"\nTotal local accounts: {len(accounts)}")

        for account in accounts:
            print(f"\nAccount: {account.get('Name', 'Unknown')}")
            print(f"Enabled: {account.get('Enabled', 'Unknown')}")
            print(f"Last logon: {account.get('LastLogon') or 'Unavailable'}")
            print(
                "Password required: "
                f"{account.get('PasswordRequired', 'Unknown')}"
            )
            print(
                "Password expires: "
                f"{account.get('PasswordExpires', 'Unknown')}"
            )

        disabled_count = sum(
            1 for account in accounts
            if account.get("Enabled") is False
        )

        project_root = Path(__file__).resolve().parents[2]
        report_dir = project_root / "reports"
        report_dir.mkdir(parents=True, exist_ok=True)

        report = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "total_accounts": len(accounts),
            "disabled_accounts": disabled_count,
            "accounts": accounts
        }

        report_file = report_dir / "user_account_inventory.json"
        report_file.write_text(
            json.dumps(report, indent=4, default=str),
            encoding="utf-8"
        )

        print("\n===== ACCOUNT SUMMARY =====")
        print(f"Total accounts: {len(accounts)}")
        print(f"Disabled accounts: {disabled_count}")
        print(f"Report saved: {report_file}")

    except subprocess.TimeoutExpired:
        print("Account audit timed out.")
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Account audit failed: {error}")

    print("\n===== ACCOUNT AUDIT COMPLETE =====")
    print("No Windows account settings were modified.")
