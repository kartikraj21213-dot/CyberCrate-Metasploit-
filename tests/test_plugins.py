import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.plugin_manager import PluginManager

manager = PluginManager(ROOT)
plugins = manager.discover()

print("===== CYBERCRATE PLUGIN MANAGER TEST =====")
manager.show_plugins()

assert "security_basics" in plugins
print("Plugin discovery test: PASSED")
