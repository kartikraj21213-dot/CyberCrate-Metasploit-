import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.module_manager import ModuleManager

manager = ModuleManager(ROOT)
manager.discover()
manager.show_modules()

module = manager.get_module("system_information")

if module:
    print("\nSystem information module discovery: PASSED")
else:
    raise SystemExit("System information module discovery: FAILED")
