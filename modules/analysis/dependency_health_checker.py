"""CyberCrate dependency health checker."""

import importlib.metadata
import platform
import subprocess
import sys
from pathlib import Path


MODULE_INFO = {
    "name": "dependency_health_checker",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Checks Python runtime and project dependency health.",
    "tags": ["dependencies", "python", "diagnostics", "defensive"]
}


def run(args=None):
    print("\n===== CYBERCRATE DEPENDENCY HEALTH CHECKER =====")

    print(f"\nPython version : {platform.python_version()}")
    print(f"Python path    : {sys.executable}")
    print(f"Operating system: {platform.system()}")

    try:
        pip_result = subprocess.run(
            [sys.executable, "-m", "pip", "--version"],
            capture_output=True,
            text=True,
            timeout=15,
            check=False
        )

        if pip_result.returncode == 0:
            print(f"Pip version    : {pip_result.stdout.strip()}")
        else:
            print("Pip version    : Unavailable")
    except (OSError, subprocess.TimeoutExpired):
        print("Pip version    : Unavailable")

    installed = {
        package.metadata["Name"].lower(): package.version
        for package in importlib.metadata.distributions()
        if package.metadata.get("Name")
    }

    print(f"\nInstalled packages: {len(installed)}")

    requirements_file = Path(__file__).resolve().parents[2] / "requirements.txt"
    required = []

    if requirements_file.is_file():
        for line in requirements_file.read_text(
            encoding="utf-8-sig",
            errors="replace"
        ).splitlines():
            line = line.strip()

            if not line or line.startswith("#") or line.startswith(("-", "--")):
                continue

            package_name = line.split(";")[0].strip()
            package_name = package_name.split("[")[0].strip()
            package_name = package_name.split("==")[0].strip()
            package_name = package_name.split(">=")[0].strip()
            package_name = package_name.split("<=")[0].strip()
            package_name = package_name.split("~=")[0].strip()
            package_name = package_name.split("!=")[0].strip()

            if package_name:
                required.append(package_name)

    print("\n===== REQUIRED DEPENDENCIES =====")

    missing = []

    if not required:
        print("No external dependencies are currently listed.")
    else:
        for name in required:
            if name.lower() in installed:
                print(f"[PASS] {name}: {installed[name]}")
            else:
                print(f"[WARN] {name}: Not installed")
                missing.append(name)

    print("\n===== HEALTH SUMMARY =====")
    print(f"Installed packages : {len(installed)}")
    print(f"Required packages  : {len(required)}")
    print(f"Missing packages   : {len(missing)}")

    if missing:
        print("Status: REVIEW REQUIRED")
    else:
        print("Status: HEALTHY")

    print("\nThis checker does not install or modify packages.")
    print("\n===== DEPENDENCY CHECK COMPLETE =====")
