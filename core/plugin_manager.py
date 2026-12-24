"""CyberCrate trusted plugin manager."""

import importlib
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass
class PluginInfo:
    name: str
    version: str
    description: str
    module_path: str


class PluginManager:
    def __init__(self, project_root):
        self.project_root = Path(project_root)
        self.plugin_directory = self.project_root / "plugins"
        self.plugins = {}

    def discover(self):
        self.plugins.clear()
        self.plugin_directory.mkdir(parents=True, exist_ok=True)

        for file in sorted(self.plugin_directory.glob("*.py")):
            if file.name.startswith("_"):
                continue

            plugin_name = file.stem

            if not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]*", plugin_name):
                continue

            try:
                module_path = f"plugins.{plugin_name}"
                module = importlib.import_module(module_path)
                metadata = getattr(module, "PLUGIN_INFO", None)

                if not isinstance(metadata, dict):
                    continue

                name = metadata.get("name")
                version = metadata.get("version")
                description = metadata.get("description")

                if not all(
                    isinstance(value, str) and value.strip()
                    for value in (name, version, description)
                ):
                    continue

                if name in self.plugins:
                    continue

                self.plugins[name] = PluginInfo(
                    name=name,
                    version=version,
                    description=description,
                    module_path=module_path
                )

            except Exception:
                continue

        return self.plugins

    def list_plugins(self):
        return sorted(
            self.plugins.values(),
            key=lambda plugin: plugin.name.lower()
        )

    def show_plugins(self):
        plugins = self.list_plugins()

        print("\nCyberCrate Plugin Library")
        print("=" * 65)

        if not plugins:
            print("No trusted plugins discovered.")

        for plugin in plugins:
            print(f"Name        : {plugin.name}")
            print(f"Version     : {plugin.version}")
            print(f"Description : {plugin.description}")
            print(f"Path        : {plugin.module_path}")
            print("-" * 65)

        print(f"Total plugins: {len(plugins)}\n")
