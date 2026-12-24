"""CyberCrate Security Posture Dashboard."""

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path


MODULE_INFO = {
    "name": "security_posture_dashboard",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Summarizes CyberCrate defensive framework health and audit activity.",
    "tags": ["dashboard", "security", "health", "reporting", "defensive"]
}


def run(args=None):
    print("\n===== CYBERCRATE SECURITY POSTURE DASHBOARD =====")

    root = Path(__file__).resolve().parents[2]

    def count_python_files(folder):
        path = root / folder
        return len(list(path.rglob("*.py"))) if path.exists() else 0

    modules = count_python_files("modules")
    plugins = count_python_files("plugins")

    log_path = root / "logs" / "cybercrate.log"
    log_counts = {
        "INFO": 0,
        "WARNING": 0,
        "ERROR": 0,
        "CRITICAL": 0
    }

    if log_path.exists():
        try:
            for line in log_path.read_text(
                encoding="utf-8", errors="replace"
            ).splitlines():
                for level in log_counts:
                    if f"| {level} |" in line:
                        log_counts[level] += 1
                        break
        except OSError:
            pass

    database_path = root / "data" / "cybercrate.db"
    database_status = (
        "Available" if database_path.exists() else "Not initialized"
    )

    reports_path = root / "reports"
    reports_path.mkdir(parents=True, exist_ok=True)
    report_count = len(list(reports_path.glob("*")))

    try:
        total, used, free = shutil.disk_usage(root)
        disk = {
            "total_gb": round(total / (1024 ** 3), 2),
            "used_gb": round(used / (1024 ** 3), 2),
            "free_gb": round(free / (1024 ** 3), 2)
        }
    except OSError:
        disk = {"status": "Unavailable"}

    try:
        project_size = sum(
            file.stat().st_size
            for file in root.rglob("*")
            if file.is_file()
            and ".venv" not in file.parts
            and ".git" not in file.parts
        )
        project_size_mb = round(project_size / (1024 ** 2), 2)
    except OSError:
        project_size_mb = None

    dashboard = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "framework": "CyberCrate",
        "version": "1.0.0",
        "module_python_files": modules,
        "plugin_python_files": plugins,
        "database_status": database_status,
        "report_files": report_count,
        "log_activity": log_counts,
        "disk": disk,
        "project_size_mb_excluding_venv_and_git": project_size_mb,
        "limitations": (
            "File counts are not the same as successfully discovered "
            "modules or plugins. Log counts reflect matching entries "
            "in the CyberCrate log only."
        )
    }

    print(f"\nModules (Python files): {modules}")
    print(f"Plugins (Python files): {plugins}")
    print(f"Database: {database_status}")
    print(f"Report files: {report_count}")
    print(f"Log activity: {log_counts}")
    print(f"Disk information: {disk}")
    print(f"Project size excluding venv/git: {project_size_mb} MB")

    report_file = reports_path / "security_posture_dashboard.json"
    report_file.write_text(
        json.dumps(dashboard, indent=4),
        encoding="utf-8"
    )

    print(f"\nDashboard report saved: {report_file}")
    print("\n===== DASHBOARD COMPLETE =====")
