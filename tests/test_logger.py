import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.logger import CyberCrateLogger

logger = CyberCrateLogger(ROOT / "logs" / "cybercrate.log")

logger.info("CyberCrate logging system initialized")
logger.warning("Logging test warning")
logger.error("Logging test error")

print("===== LOGGING TEST =====")
print(f"Log file: {logger.log_path}")
print(f"File exists: {logger.log_path.exists()}")

print("\nLog contents:")
print(logger.log_path.read_text(encoding="utf-8"))

logger.close()
print("Logging test: PASSED")
