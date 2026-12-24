"""CyberCrate Windows Security Policy Auditor."""

import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path


MODULE_INFO = {
    "name": "windows_security_policy_auditor",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Reviews selected local Windows account security policies.",
    "tags": ["windows", "security", "policy", "accounts", "audit"]
}


def run(args=None):
    print("\n===== WINDOWS SECURITY POLICY AUDITOR =====")

    if platform.system() != "Windows":
        print("This module currently supports Windows only.")
        return

    command = (
        "$policy = net accounts 2>&1; "
        "$exitCode = $LASTEXITCODE; "
        "[PSCustomObject]@{ExitCode=$exitCode; Output=@($policy)} | "
        "ConvertTo-Json -Depth 3 -Compress"
    )

    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", command],
            capture_output=True,
            text=True,
            timeout=25,
            check=False
        )

        if result.returncode != 0 or not result.stdout.strip():
            print("Security policy information unavailable.")
            if result.stderr.strip():
                print(result.stderr.strip())
            return

        data = json.loads(result.stdout)
        policy_output = data.get("Output") or []

        if isinstance(policy_output, str):
            policy_output = [policy_output]

        print("\n===== LOCAL ACCOUNT POLICY =====")
        for line in policy_output:
            print(line)

        report = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "command_exit_code": data.get("ExitCode"),
            "retrieval_status": (
                "available" if data.get("ExitCode") == 0 else "limited"
            ),
            "policy_information": policy_output,
            "limitations": (
                "This report covers the output of the Windows net accounts "
                "command only. It is not a complete security-policy assessment."
            )
        }

        project_root = Path(__file__).resolve().parents[2]
        report_dir = project_root / "reports"
        report_dir.mkdir(parents=True, exist_ok=True)

        report_file = report_dir / "windows_security_policy_audit.json"
        report_file.write_text(
            json.dumps(report, indent=4, default=str),
            encoding="utf-8"
        )

        print("\n===== POLICY AUDIT SUMMARY =====")
        print(f"Retrieval status: {report['retrieval_status']}")
        print(f"Report saved: {report_file}")

    except subprocess.TimeoutExpired:
        print("Security policy audit timed out.")
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Policy audit failed: {error}")

    print("\n===== POLICY AUDIT COMPLETE =====")
    print("No account or security policies were modified.")
