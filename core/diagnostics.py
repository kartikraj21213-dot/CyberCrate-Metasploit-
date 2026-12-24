"""CyberCrate framework diagnostics."""

import os
import sys
import shutil
import sqlite3
from pathlib import Path


class Diagnostics:
    def __init__(self, root, config, module_manager, plugin_manager):
        self.root = Path(root)
        self.config = config
        self.module_manager = module_manager
        self.plugin_manager = plugin_manager

    def run(self):
        results = []

        def add(name, passed, detail):
            results.append({
                "name": name,
                "passed": bool(passed),
                "detail": detail
            })

        config_file = self.root / "config" / "settings.json"
        add("Configuration", config_file.is_file(), str(config_file))

        required_dirs = [
            "app", "core", "config", "data",
            "database", "logs", "modules", "plugins", "tests"
        ]

        missing = [
            name for name in required_dirs
            if not (self.root / name).is_dir()
        ]

        add(
            "Project directories",
            not missing,
            "All required directories present"
            if not missing else "Missing: " + ", ".join(missing)
        )

        add(
            "Python runtime",
            sys.version_info >= (3, 10),
            sys.version.split()[0]
        )

        db_path = self.root / self.config["database"]["path"]

        try:
            db_path.parent.mkdir(parents=True, exist_ok=True)
            connection = sqlite3.connect(str(db_path))
            connection.execute("SELECT 1")
            connection.close()
            add("Database", True, "SQLite connection successful")
        except Exception as error:
            add("Database", False, str(error))

        log_path = self.root / self.config["logging"]["path"]

        try:
            log_path.parent.mkdir(parents=True, exist_ok=True)
            with log_path.open("a", encoding="utf-8"):
                pass
            add("Logging", True, "Log file accessible")
        except Exception as error:
            add("Logging", False, str(error))

        try:
            modules = self.module_manager.discover()
            add("Module manager", True, f"{len(modules)} modules discovered")
        except Exception as error:
            add("Module manager", False, str(error))

        try:
            plugins = self.plugin_manager.discover()
            add("Plugin manager", True, f"{len(plugins)} plugins discovered")
        except Exception as error:
            add("Plugin manager", False, str(error))

        disk = shutil.disk_usage(self.root)
        free_gb = disk.free / (1024 ** 3)

        add("Disk space", disk.free > 0, f"{free_gb:.2f} GB free")

        return results

    def display(self):
        results = self.run()

        print("\n===== CYBERCRATE SYSTEM DIAGNOSTICS =====")
        print("=" * 65)

        passed = 0

        for result in results:
            status = "PASS" if result["passed"] else "FAIL"

            if result["passed"]:
                passed += 1

            print(f"[{status:<4}] {result['name']:<22} {result['detail']}")

        print("=" * 65)
        print(f"Results: {passed}/{len(results)} checks passed")

        if passed == len(results):
            print("CyberCrate health: HEALTHY")
        else:
            print("CyberCrate health: ATTENTION REQUIRED")

        return passed == len(results)
