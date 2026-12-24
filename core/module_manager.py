"""CyberCrate validated module management."""

import importlib
import pkgutil
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ModuleInfo:
    name: str
    category: str
    description: str
    module_path: str
    version: str = "1.0.0"
    author: str = "Unknown"
    tags: tuple = ()
    runnable: bool = False


class ModuleManager:
    CATEGORIES = ("auxiliary", "scanner", "analysis")

    def __init__(self, project_root):
        self.project_root = Path(project_root)
        self.modules = {}

    def discover(self):
        discovered = {}

        for category in self.CATEGORIES:
            package_name = f"modules.{category}"

            try:
                package = importlib.import_module(package_name)
            except ImportError as error:
                print(f"Module category error: {category}: {error}")
                continue

            for item in pkgutil.iter_modules(
                package.__path__, package_name + "."
            ):
                try:
                    module = importlib.import_module(item.name)
                    metadata = getattr(module, "MODULE_INFO", None)

                    if not isinstance(metadata, dict):
                        continue

                    name = metadata.get("name")
                    description = metadata.get("description")
                    version = metadata.get("version", "1.0.0")
                    author = metadata.get("author", "Unknown")
                    tags = metadata.get("tags", [])

                    if not isinstance(name, str) or not re.fullmatch(
                        r"[a-zA-Z][a-zA-Z0-9_]*", name
                    ):
                        continue

                    if not isinstance(description, str) or not description.strip():
                        continue

                    if not isinstance(version, str) or not version.strip():
                        continue

                    if not isinstance(author, str) or not author.strip():
                        continue

                    if not isinstance(tags, (list, tuple)):
                        continue

                    if not all(isinstance(tag, str) for tag in tags):
                        continue

                    if name in discovered:
                        print(f"Duplicate module ignored: {name}")
                        continue

                    discovered[name] = ModuleInfo(
                        name=name,
                        category=category,
                        description=description.strip(),
                        module_path=item.name,
                        version=version.strip(),
                        author=author.strip(),
                        tags=tuple(tags),
                        runnable=callable(getattr(module, "run", None))
                    )

                except Exception as error:
                    print(f"Could not load {item.name}: {error}")

        self.modules = discovered
        return self.list_modules()

    def list_modules(self):
        return sorted(
            self.modules.values(),
            key=lambda module: (module.category, module.name.lower())
        )

    def get_module(self, name):
        if not isinstance(name, str):
            return None

        for module in self.modules.values():
            if module.name.lower() == name.lower():
                return module

        return None

    def search_modules(self, query):
        query = query.strip().lower()

        if not query:
            return []

        return [
            module for module in self.list_modules()
            if query in module.name.lower()
            or query in module.description.lower()
            or query in module.category.lower()
            or any(query in tag.lower() for tag in module.tags)
        ]

    def get_categories(self):
        counts = {category: 0 for category in self.CATEGORIES}

        for module in self.modules.values():
            counts[module.category] += 1

        return counts

    def show_modules(self):
        modules = self.list_modules()

        print("\nCyberCrate Module Library")
        print("=" * 70)

        if not modules:
            print("No valid modules installed.")
            return

        for module in modules:
            print(f"\nName        : {module.name}")
            print(f"Category    : {module.category}")
            print(f"Version     : {module.version}")
            print(f"Description : {module.description}")
            print(f"Runnable    : {'Yes' if module.runnable else 'No'}")
            print(f"Path        : {module.module_path}")

        print("\n" + "=" * 70)
        print(f"Total modules: {len(modules)}")

    def generate_documentation(self):
        modules = self.list_modules()
        docs_dir = self.project_root / "docs"
        docs_dir.mkdir(parents=True, exist_ok=True)

        output = [
            "# CyberCrate Module Catalogue",
            "",
            "Automatically generated module documentation.",
            "",
            f"Total modules: {len(modules)}",
            "",
            "## Module Categories",
            ""
        ]

        for category, count in self.get_categories().items():
            output.append(f"- **{category}**: {count}")

        output.extend(["", "## Available Modules", ""])

        if not modules:
            output.append("No valid modules discovered.")

        for module in modules:
            output.extend([
                f"### {module.name}",
                "",
                f"- **Category:** {module.category}",
                f"- **Version:** {module.version}",
                f"- **Author:** {module.author}",
                f"- **Description:** {module.description}",
                f"- **Runnable:** {'Yes' if module.runnable else 'No'}",
                f"- **Path:** `{module.module_path}`",
                f"- **Tags:** {', '.join(module.tags) if module.tags else 'None'}",
                ""
            ])

        output.extend([
            "---",
            "",
            "Generated by CyberCrate.",
            ""
        ])

        output_file = docs_dir / "MODULE_CATALOG.md"
        output_file.write_text("\n".join(output), encoding="utf-8")

        return output_file
