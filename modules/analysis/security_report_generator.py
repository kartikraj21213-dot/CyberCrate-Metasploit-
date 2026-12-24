"""CyberCrate defensive security report generator."""

from datetime import datetime, timezone
from pathlib import Path
import platform

from core.module_manager import ModuleManager


MODULE_INFO = {
    "name": "security_report_generator",
    "version": "1.1.0",
    "author": "CyberCrate",
    "description": "Generates timestamped defensive security summary reports.",
    "tags": ["reporting", "security", "documentation", "defensive"]
}


def run(args=None):
    print("\n===== CYBERCRATE SECURITY REPORT GENERATOR =====")

    project_root = Path(__file__).resolve().parents[2]
    report_dir = project_root / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc)
    log_file = project_root / "logs" / "cybercrate.log"

    log_summary = {
        "INFO": 0,
        "WARNING": 0,
        "ERROR": 0,
        "CRITICAL": 0
    }

    if log_file.is_file():
        try:
            for line in log_file.read_text(
                encoding="utf-8",
                errors="replace"
            ).splitlines():
                for level in log_summary:
                    if f"| {level} |" in line:
                        log_summary[level] += 1
                        break
        except OSError:
            print("Warning: Log summary unavailable.")

    manager = ModuleManager(str(project_root / "modules"))
    modules = manager.discover()

    report = [
        "# CyberCrate Defensive Security Report",
        "",
        f"- **Generated:** {timestamp.isoformat()}",
        "- **Framework:** CyberCrate",
        "- **Report type:** Defensive summary",
        "",
        "## Environment",
        "",
        f"- **Operating system:** {platform.system()}",
        f"- **Platform version:** {platform.release()}",
        f"- **Python version:** {platform.python_version()}",
        "",
        "## Application Log Summary",
        ""
    ]

    for level, count in log_summary.items():
        report.append(f"- **{level}:** {count}")

    report.extend([
        "",
        "## Available Defensive Modules",
        "",
        f"**Total discovered modules:** {len(modules)}",
        ""
    ])

    for module in sorted(modules, key=lambda item: item.name.lower()):
        report.append(
            f"- **{module.name}** ({module.category}) — "
            f"{module.description}"
        )

    report.extend([
        "",
        "## Review Recommendations",
        "",
        "1. Review Windows security configuration.",
        "2. Investigate application errors and warnings.",
        "3. Maintain verified backups.",
        "4. Review file integrity reports.",
        "5. Keep software and security protections updated.",
        "",
        "## Report Limitations",
        "",
        "- This report summarizes environment and application log information.",
        "- Module discovery does not mean every module was executed.",
        "- This report is not a complete security assessment.",
        "",
        "---",
        "Generated automatically by CyberCrate."
    ])

    filename = timestamp.strftime("security_report_%Y%m%d_%H%M%S.md")
    output_file = report_dir / filename

    output_file.write_text(
        "\n".join(report) + "\n",
        encoding="utf-8"
    )

    print("\nReport generated successfully.")
    print(f"Location: {output_file}")
    print(f"Modules discovered: {len(modules)}")
    print(f"Log entries analyzed: {sum(log_summary.values())}")
    print("\n===== REPORT GENERATION COMPLETE =====")
