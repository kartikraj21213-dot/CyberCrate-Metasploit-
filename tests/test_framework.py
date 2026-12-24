import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.command_registry import CommandRegistry
from core.module_manager import ModuleManager
from core.plugin_manager import PluginManager
from core.diagnostics import Diagnostics
from database.database_manager import DatabaseManager


class CyberCrateTests(unittest.TestCase):

    def test_configuration(self):
        with (ROOT / "config/settings.json").open(
            encoding="utf-8-sig"
        ) as f:
            config = json.load(f)

        self.assertEqual(config["name"], "CyberCrate")
        self.assertEqual(config["version"], "1.0.0")
        self.assertEqual(config["max_distribution_size_mb"], 600)

    def test_command_registry(self):
        registry = CommandRegistry()
        executed = []

        registry.register(
            "test_command",
            "Test command",
            lambda args: executed.append(True)
        )

        registry.execute("test_command", [])
        self.assertTrue(executed)

    def test_module_discovery(self):
        self.assertGreaterEqual(
            len(ModuleManager(ROOT).discover()), 1
        )

    def test_plugin_discovery(self):
        self.assertGreaterEqual(
            len(PluginManager(ROOT).discover()), 1
        )

    def test_database_operations(self):
        with tempfile.TemporaryDirectory() as temporary:
            database = DatabaseManager(
                Path(temporary) / "test.db"
            )

            record_id = database.add_assessment(
                "Automated Test",
                "Framework",
                "Testing"
            )

            records = database.list_assessments()
            self.assertEqual(len(records), 1)
            self.assertEqual(records[0]["status"], "Open")
            self.assertTrue(database.close_assessment(record_id))
            self.assertEqual(
                database.list_assessments()[0]["status"],
                "Closed"
            )
            self.assertFalse(database.close_assessment(-1))

    def test_logging_configuration(self):
        with (ROOT / "config/settings.json").open(
            encoding="utf-8-sig"
        ) as f:
            config = json.load(f)

        self.assertTrue(config["logging"]["enabled"])
        self.assertTrue(
            (ROOT / config["logging"]["path"]).parent.is_dir()
        )

    def test_system_diagnostics(self):
        with (ROOT / "config/settings.json").open(
            encoding="utf-8-sig"
        ) as f:
            config = json.load(f)

        diagnostics = Diagnostics(
            ROOT,
            config,
            ModuleManager(ROOT),
            PluginManager(ROOT)
        )

        results = diagnostics.run()
        self.assertTrue(all(r["passed"] for r in results))


if __name__ == "__main__":
    unittest.main(verbosity=2)
