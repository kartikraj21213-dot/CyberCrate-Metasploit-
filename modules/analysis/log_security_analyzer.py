"""Read-only CyberCrate application log analyzer."""

from collections import Counter
from pathlib import Path


MODULE_INFO = {
    "name": "log_security_analyzer",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Analyzes CyberCrate application logs and summarizes security-related warnings and errors.",
    "tags": ["logs", "analysis", "monitoring", "defensive"]
}


def run(args=None):
    print("\n===== CYBERCRATE LOG SECURITY ANALYZER =====")

    project_root = Path(__file__).resolve().parents[2]
    log_file = project_root / "logs" / "cybercrate.log"

    if not log_file.is_file():
        print("CyberCrate log file was not found.")
        return

    try:
        content = log_file.read_text(
            encoding="utf-8",
            errors="replace"
        )
    except OSError as error:
        print(f"Unable to read log file: {error}")
        return

    lines = content.splitlines()
    levels = Counter()
    errors = []

    for line in lines:
        for level in ("INFO", "WARNING", "ERROR", "CRITICAL"):
            if f"| {level} |" in line:
                levels[level] += 1

                if level in ("ERROR", "CRITICAL"):
                    errors.append(line)

                break

    print(f"\nLog file       : {log_file}")
    print(f"Total entries  : {len(lines)}")
    print(f"File size      : {log_file.stat().st_size} bytes")

    print("\n--- Log Level Summary ---")
    for level in ("INFO", "WARNING", "ERROR", "CRITICAL"):
        print(f"{level:<12}: {levels[level]}")

    print("\n--- Recent Error Entries ---")

    if errors:
        for entry in errors[-5:]:
            print(entry[:300])
    else:
        print("No ERROR or CRITICAL entries found.")

    print("\n--- Recommendations ---")

    if levels["CRITICAL"] or levels["ERROR"]:
        print("Review error entries and investigate their causes.")
    elif levels["WARNING"]:
        print("Review warnings and check whether corrective action is needed.")
    else:
        print("No recorded warnings or errors were detected.")

    print("\n===== LOG ANALYSIS COMPLETE =====")
