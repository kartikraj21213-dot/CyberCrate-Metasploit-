"""Read-only file integrity monitoring using SHA-256."""

import hashlib
import json
from pathlib import Path


MODULE_INFO = {
    "name": "file_integrity_monitor",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Creates and checks SHA-256 baselines for selected files.",
    "tags": ["integrity", "sha256", "monitoring", "defensive"]
}


def calculate_hash(file_path):
    digest = hashlib.sha256()

    with file_path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def run(args=None):
    print("\n===== CYBERCRATE FILE INTEGRITY MONITOR =====")
    print("Commands: baseline <file-or-folder> | check | help")

    arguments = args or []

    if not arguments or arguments[0].lower() == "help":
        print("\nExample:")
        print("run file_integrity_monitor baseline docs")
        print("run file_integrity_monitor check")
        return

    project_root = Path(__file__).resolve().parents[2]
    baseline_file = project_root / "data" / "integrity_baseline.json"
    action = arguments[0].lower()

    if action == "baseline":
        if len(arguments) < 2:
            print("Usage: run file_integrity_monitor baseline <path>")
            return

        target = Path(arguments[1]).expanduser()

        if not target.is_absolute():
            target = (Path.cwd() / target).resolve()

        if not target.exists():
            print("Target path does not exist.")
            return

        if target.is_file():
            files = [target]
        else:
            files = [
                item for item in target.rglob("*")
                if item.is_file()
                and item.resolve() != baseline_file.resolve()
            ]

        records = {}

        for item in files:
            try:
                records[str(item.resolve())] = calculate_hash(item)
            except OSError:
                print(f"Skipped unreadable file: {item}")

        baseline_file.parent.mkdir(parents=True, exist_ok=True)
        baseline_file.write_text(
            json.dumps(records, indent=4),
            encoding="utf-8"
        )

        print(f"\nBaseline saved: {baseline_file}")
        print(f"Files recorded: {len(records)}")
        return

    if action == "check":
        if not baseline_file.is_file():
            print("No baseline found. Create one first.")
            return

        try:
            records = json.loads(
                baseline_file.read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError):
            print("Baseline file could not be read.")
            return

        changed = []
        missing = []
        unchanged = 0

        for path_text, old_hash in records.items():
            item = Path(path_text)

            if not item.is_file():
                missing.append(path_text)
                continue

            try:
                current_hash = calculate_hash(item)
            except OSError:
                print(f"Could not read: {path_text}")
                continue

            if current_hash == old_hash:
                unchanged += 1
            else:
                changed.append(path_text)

        print("\n--- Integrity Results ---")
        print(f"Unchanged files : {unchanged}")
        print(f"Changed files   : {len(changed)}")
        print(f"Missing files   : {len(missing)}")

        for path_text in changed:
            print(f"[CHANGED] {path_text}")

        for path_text in missing:
            print(f"[MISSING] {path_text}")

        if not changed and not missing:
            print("\nAll recorded files passed integrity checks.")

        return

    print("Unknown action. Use baseline, check or help.")
