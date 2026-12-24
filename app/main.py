import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import os
import shlex
import json
import shutil
from datetime import datetime
from difflib import get_close_matches

from core.command_registry import CommandRegistry
from core.module_manager import ModuleManager
from core.plugin_manager import PluginManager
from core.logger import CyberCrateLogger
from core.diagnostics import Diagnostics
from database.database_manager import DatabaseManager

CONFIG_FILE = ROOT / "config" / "settings.json"

with CONFIG_FILE.open("r", encoding="utf-8-sig") as file:
    CONFIG = json.load(file)

registry = CommandRegistry()
manager = ModuleManager(ROOT)
plugin_manager = PluginManager(ROOT)
database = DatabaseManager(ROOT / CONFIG["database"]["path"])
logger = CyberCrateLogger(ROOT / CONFIG["logging"]["path"])

diagnostics = Diagnostics(
    ROOT, CONFIG, manager, plugin_manager
)

history = []
running = True


def cmd_help(args):
    print("\nAvailable Commands")
    print("=" * 65)

    for command in registry.all():
        print(f"  {command.name:<24} {command.description}")

    print()


def cmd_version(args):
    print(f"CyberCrate Framework v{CONFIG['version']}")


def cmd_info(args):
    print(f"\nName       : {CONFIG['name']}")
    print(f"Version    : {CONFIG['version']}")
    print(f"Codename   : {CONFIG['codename']}")
    print(f"Interface  : {CONFIG['interface']}")
    print(f"Size Limit : {CONFIG['max_distribution_size_mb']} MB\n")


def cmd_date(args):
    print(datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"))


def cmd_history(args):
    if not history:
        print("No commands entered yet.")
        return

    for index, entry in enumerate(history, 1):
        print(f"{index:>3}  {entry}")


def cmd_clear(args):
    os.system("cls" if os.name == "nt" else "clear")
    logger.info("Terminal screen cleared")


def cmd_modules(args):
    manager.discover()
    manager.show_modules()
    logger.info("Module library displayed")


def cmd_module_info(args):
    if len(args) != 1:
        print("Usage: module_info <module_name>")
        return

    manager.discover()
    module = manager.get_module(args[0])

    if module is None:
        print(f"Module not found: {args[0]}")
        return

    print("\\n===== MODULE INFORMATION =====")
    print(f"Name        : {module.name}")
    print(f"Category    : {module.category}")
    print(f"Version     : {module.version}")
    print(f"Author      : {module.author}")
    print(f"Description : {module.description}")
    print(f"Runnable    : {'Yes' if module.runnable else 'No'}")
    print(f"Path        : {module.module_path}")
    print(f"Tags        : {', '.join(module.tags) if module.tags else 'None'}")


def cmd_search_modules(args):
    if not args:
        print("Usage: search_modules <keyword>")
        return

    manager.discover()
    results = manager.search_modules(" ".join(args))

    print("\n===== MODULE SEARCH RESULTS =====")

    if not results:
        print("No matching modules found.")
        return

    for module in results:
        print(
            f"{module.name} | {module.category} | "
            f"{module.description}"
        )

    print(f"\nMatches found: {len(results)}")


def cmd_module_categories(args):
    manager.discover()
    categories = manager.get_categories()

    print("\n===== MODULE CATEGORIES =====")

    for category, count in categories.items():
        print(f"{category:<15} : {count}")

    print(f"Total modules   : {sum(categories.values())}")


def cmd_generate_docs(args):
    manager.discover()
    output_file = manager.generate_documentation()

    print("Module documentation generated successfully.")
    print(f"File: {output_file}")
    logger.info("Module documentation generated")


def cmd_run(args):
    if not args:
        print("Usage: run <module_name>")
        return

    manager.discover()
    module_info = manager.get_module(args[0])

    if module_info is None:
        print(f"Module not found: {args[0]}")
        logger.warning(f"Unknown module requested: {args[0]}")
        return

    try:
        import importlib
        module = importlib.import_module(module_info.module_path)

        if not callable(getattr(module, "run", None)):
            print("Module has no runnable entry point.")
            return

        logger.info(f"Module execution started: {args[0]}")
        module.run(args[1:])
        logger.info(f"Module execution completed: {args[0]}")

    except Exception as error:
        print(f"Module execution failed: {error}")
        logger.error(f"Module execution failed: {args[0]}: {error}")


def cmd_plugins(args):
    plugin_manager.discover()
    plugin_manager.show_plugins()
    logger.info("Plugin library displayed")


def cmd_plugin_info(args):
    if len(args) != 1:
        print("Usage: plugin_info <plugin_name>")
        return

    plugin_manager.discover()

    plugin = next(
        (item for item in plugin_manager.list_plugins()
         if item.name.lower() == args[0].lower()),
        None
    )

    if plugin is None:
        print(f"Plugin not found: {args[0]}")
        logger.warning(f"Unknown plugin requested: {args[0]}")
        return

    print("\nPlugin Information")
    print("=" * 45)
    print(f"Name        : {plugin.name}")
    print(f"Version     : {plugin.version}")
    print(f"Description : {plugin.description}")
    print(f"Path        : {plugin.module_path}")
    print("=" * 45)


def cmd_db_status(args):
    print(f"Database: {database.database_path}")
    print("Status  : Available")


def cmd_db_add(args):
    if len(args) < 2:
        print('Usage: db_add "Title" "Category" "Description"')
        return

    record_id = database.add_assessment(
        args[0], args[1], " ".join(args[2:])
    )

    print(f"Assessment saved successfully. Record ID: {record_id}")
    logger.info(f"Assessment created: ID {record_id}")


def cmd_db_list(args):
    records = database.list_assessments()

    if not records:
        print("No assessment records found.")
        return

    print("\nSaved Assessment Records")
    print("=" * 75)

    for record in records:
        print(
            f"ID: {record['id']} | "
            f"Title: {record['title']} | "
            f"Category: {record['category']} | "
            f"Status: {record['status']}"
        )

    print("=" * 75)


def cmd_db_close(args):
    if len(args) != 1 or not args[0].isdigit():
        print("Usage: db_close <record_id>")
        return

    if database.close_assessment(int(args[0])):
        print("Assessment closed successfully.")
        logger.info(f"Assessment closed: ID {args[0]}")
    else:
        print("Assessment record not found.")


def cmd_logs(args):
    log_path = ROOT / CONFIG["logging"]["path"]

    if log_path.exists():
        print("\n===== CYBERCRATE APPLICATION LOGS =====")
        print(log_path.read_text(encoding="utf-8")[-10000:])
    else:
        print("No log file found.")


def cmd_status(args):
    print("\n===== CYBERCRATE FRAMEWORK STATUS =====")
    print(f"Version       : {CONFIG['version']}")
    print(f"Python        : {sys.version.split()[0]}")
    print(f"Modules       : {len(manager.discover())}")
    print(f"Plugins       : {len(plugin_manager.discover())}")
    print(f"Database      : {'Available' if database.database_path.exists() else 'Missing'}")
    print(f"Logging       : {'Enabled' if CONFIG['logging']['enabled'] else 'Disabled'}")


def cmd_check(args):
    diagnostics.display()
    logger.info("System diagnostics completed")


def cmd_config(args):
    print("\n===== CYBERCRATE CONFIGURATION =====")
    print(json.dumps(CONFIG, indent=4))


def cmd_disk_info(args):
    disk = shutil.disk_usage(ROOT)

    print("\n===== DISK INFORMATION =====")
    print(f"Total : {disk.total / (1024**3):.2f} GB")
    print(f"Used  : {disk.used / (1024**3):.2f} GB")
    print(f"Free  : {disk.free / (1024**3):.2f} GB")


def cmd_exit(args):
    global running
    logger.info("CyberCrate shutdown requested")
    running = False


def register_commands():
    commands = [
        ("help", "Display available commands", cmd_help),
        ("version", "Display framework version", cmd_version),
        ("info", "Display project information", cmd_info),
        ("date", "Display current date and time", cmd_date),
        ("history", "Display session command history", cmd_history),
        ("clear", "Clear terminal screen", cmd_clear),
        ("modules", "List available modules", cmd_modules),
        ("module_info", "Display detailed module information", cmd_module_info),
        ("search_modules", "Search modules by keyword", cmd_search_modules),
        ("module_categories", "Display module categories", cmd_module_categories),
        ("generate_docs", "Generate module documentation", cmd_generate_docs),
        ("run", "Run a defensive module", cmd_run),
        ("plugins", "List discovered plugins", cmd_plugins),
        ("plugin_info", "Display plugin information", cmd_plugin_info),
        ("db_status", "Check database status", cmd_db_status),
        ("db_add", "Add an assessment record", cmd_db_add),
        ("db_list", "List assessment records", cmd_db_list),
        ("db_close", "Close an assessment record", cmd_db_close),
        ("logs", "Display application logs", cmd_logs),
        ("status", "Display framework status", cmd_status),
        ("check", "Run system diagnostics", cmd_check),
        ("config", "Display framework configuration", cmd_config),
        ("disk_info", "Display disk space information", cmd_disk_info),
        ("exit", "Close CyberCrate", cmd_exit)
    ]

    for name, description, handler in commands:
        registry.register(name, description, handler)


def main():
    global running

    try:
        manager.discover()
        plugin_manager.discover()
        register_commands()

        logger.info("CyberCrate started successfully")

        print(r"""
   ____      __              ______           __
  / ___/__  / /_  ___  _____/ ____/________  / /_
 / /__/ _ \/ __ \/ _ \/ ___/ /   / ___/ __ \/ __/
/ \___/\___/_.__/\___/_/  /_/   /_/  /_/ /\__/

       CYBERCRATE SECURITY FRAMEWORK
       Project Genesis | Version 1.0.0
       Defensive Security & Learning Console
=====================================================
""")

        print(f"Loaded modules : {len(manager.modules)}")
        print(f"Loaded plugins : {len(plugin_manager.plugins)}")
        print("Database       : Connected")
        print("Logging        : Enabled")
        print("Diagnostics    : Available")
        print("Type 'help' to see available commands.\n")

        while running:
            try:
                raw = input("cc > ").strip()

                if not raw:
                    continue

                try:
                    parts = shlex.split(raw)
                except ValueError as error:
                    print(f"Input error: {error}")
                    logger.warning(f"Command parsing error: {error}")
                    continue

                history.append(raw)
                command_name = parts[0].lower()

                if command_name != "logs":
                    logger.info(f"Command executed: {command_name}")

                if not registry.execute(command_name, parts[1:]):
                    print(f"Unknown command: {command_name}")

                    suggestions = get_close_matches(
                        command_name,
                        [item.name for item in registry.all()],
                        n=3,
                        cutoff=0.55
                    )

                    if suggestions:
                        print("Did you mean: " + ", ".join(suggestions) + "?")

                    logger.warning(f"Unknown command: {command_name}")

            except KeyboardInterrupt:
                print("\nUse 'exit' to close CyberCrate.")

            except EOFError:
                print("\nClosing CyberCrate.")
                break

    finally:
        logger.info("CyberCrate session ended")
        logger.close()


if __name__ == "__main__":
    main()
