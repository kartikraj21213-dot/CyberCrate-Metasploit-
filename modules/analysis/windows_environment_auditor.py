"""CyberCrate Windows System Environment Auditor."""

import json
import os
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path


MODULE_INFO = {
    "name": "windows_environment_auditor",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Audits Windows runtime and system environment information.",
    "tags": ["windows", "environment", "runtime", "audit", "defensive"]
}


def run(args=None):
    print("\n===== WINDOWS SYSTEM ENVIRONMENT AUDITOR =====")

    if platform.system() != "Windows":
        print("This module currently supports Windows only.")
        return

    important_paths = {
        "Windows directory": os.environ.get("WINDIR"),
        "System directory": os.environ.get("SYSTEMROOT"),
        "Program Files": os.environ.get("ProgramFiles"),
        "User profile": os.environ.get("USERPROFILE"),
        "Temporary directory": os.environ.get("TEMP"),
    }

    environment_names = sorted(os.environ.keys())

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "operating_system": platform.system(),
        "windows_release": platform.release(),
        "windows_version": platform.version(),
        "architecture": platform.architecture()[0],
        "machine": platform.machine(),
        "python_version": sys.version,
        "python_executable": sys.executable,
        "environment_variable_names": environment_names,
        "important_paths": important_paths,
    }

    print(f"\nOperating system: {report['operating_system']}")
    print(f"Windows release: {report['windows_release']}")
    print(f"Windows build: {report['windows_version']}")
    print(f"Architecture: {report['architecture']}")
    print(f"Machine: {report['machine']}")
    print(f"Python version: {platform.python_version()}")
    print(f"Python executable: {sys.executable}")

    print("\n===== IMPORTANT SYSTEM PATHS =====")
    for name, value in important_paths.items():
        print(f"{name}: {value or 'Unavailable'}")

    print("\n===== ENVIRONMENT INVENTORY =====")
    print(f"Environment variable names found: {len(environment_names)}")
    print("Variable values are intentionally not displayed.")

    project_root = Path(__file__).resolve().parents[2]
    report_dir = project_root / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)

    report_file = report_dir / "windows_environment_audit.json"
    report_file.write_text(
        json.dumps(report, indent=4, default=str),
        encoding="utf-8"
    )

    print("\n===== ENVIRONMENT AUDIT SUMMARY =====")
    print(f"Report saved: {report_file}")
    print("No environment variables or system settings were modified.")
    print("\n===== AUDIT COMPLETE =====")
