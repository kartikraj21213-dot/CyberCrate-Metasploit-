"""Read-only backup integrity verifier."""

import hashlib
import json
from pathlib import Path


MODULE_INFO = {
    "name": "backup_integrity_verifier",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Verifies backup files using SHA-256 checksum manifests.",
    "tags": ["backup", "integrity", "sha256", "verification"]
}


def calculate_hash(file_path):
    digest = hashlib.sha256()

    with file_path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def run(args=None):
    print("\n===== CYBERCRATE BACKUP INTEGRITY VERIFIER =====")
    print("Commands: create <folder> | verify <manifest> | help")

    arguments = args or []

    if not arguments or arguments[0].lower() == "help":
        print("\nExamples:")
        print("run backup_integrity_verifier create backups")
        print("run backup_integrity_verifier verify data/backup_manifest.json")
        return

    action = arguments[0].lower()
    project_root = Path(__file__).resolve().parents[2]

    if len(arguments) < 2:
        print("A folder or manifest path is required.")
        return

    target = Path(arguments[1]).expanduser()

    if not target.is_absolute():
        target = (Path.cwd() / target).resolve()

    if action == "create":
        if not target.is_dir():
            print("Backup folder does not exist.")
            return

        records = {}

        for item in target.rglob("*"):
            if not item.is_file():
                continue

            try:
                records[str(item.resolve())] = calculate_hash(item)
            except OSError:
                print(f"Skipped unreadable file: {item}")

        manifest = project_root / "data" / "backup_manifest.json"
        manifest.parent.mkdir(parents=True, exist_ok=True)

        manifest.write_text(
            json.dumps(records, indent=4),
            encoding="utf-8"
        )

        print(f"\nManifest created: {manifest}")
        print(f"Files recorded: {len(records)}")
        return

    if action == "verify":
        if not target.is_file():
            print("Manifest file not found.")
            return

        try:
            records = json.loads(target.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            print("Manifest could not be read.")
            return

        if not isinstance(records, dict):
            print("Invalid manifest format.")
            return

        verified = 0
        modified = 0
        missing = 0

        for path_text, expected_hash in records.items():
            if not isinstance(path_text, str) or not isinstance(expected_hash, str):
                print("Invalid manifest entry skipped.")
                continue

            item = Path(path_text)

            if not item.is_file():
                missing += 1
                print(f"[MISSING] {path_text}")
                continue

            try:
                actual_hash = calculate_hash(item)
            except OSError:
                print(f"[UNREADABLE] {path_text}")
                continue

            if actual_hash == expected_hash:
                verified += 1
            else:
                modified += 1
                print(f"[MODIFIED] {path_text}")

        print("\n--- Verification Summary ---")
        print(f"Verified : {verified}")
        print(f"Modified : {modified}")
        print(f"Missing  : {missing}")

        if modified == 0 and missing == 0:
            print("\nAll readable recorded files passed verification.")

        return

    print("Unknown action. Use create, verify or help.")
