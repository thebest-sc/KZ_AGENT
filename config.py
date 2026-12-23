
import os
from pathlib import Path


# ==========================================
# KZ_AGENT CONFIGURATION
# ==========================================

APP_NAME = "KZ_AGENT"
VERSION = "0.3.0"

# ==========================================
# AI SETTINGS
# ==========================================

AI_MODE = "hybrid"

OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "qwen2.5:3b"

CLOUD_API_URL = os.getenv("KZ_AGENT_API_URL", "")
CLOUD_API_KEY = os.getenv("KZ_AGENT_API_KEY", "")
CLOUD_MODEL = os.getenv("KZ_AGENT_CLOUD_MODEL", "")

# ==========================================
# INTERFACE
# ==========================================

UI_THEME = "light"

# ==========================================
# TASK ENGINE
# ==========================================

MAX_TASK_STEPS = 30

MAX_TASK_RETRIES = 1

TASK_STEP_TIMEOUT = 120

TASK_MAX_RUNTIME = 1800

TASK_AUTO_RESUME = False

TASK_REQUIRE_APPROVAL = True

TASK_SAVE_PROGRESS = True

# ==========================================
# TASK MEMORY
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent

DATA_DIR = PROJECT_DIR / "data"

TASK_MEMORY_DIR = DATA_DIR / "tasks"

TASK_HISTORY_FILE = DATA_DIR / "task_history.json"

TASK_STATE_FILE = DATA_DIR / "active_task.json"

# ==========================================
# EXECUTOR SETTINGS
# ==========================================

EXECUTOR_MAX_FILE_SIZE = 1_000_000

EXECUTOR_ALLOW_OVERWRITE = False

EXECUTOR_ALLOW_DELETE = False

EXECUTOR_ALLOW_TERMINAL = False

EXECUTOR_DESKTOP_ONLY = True

# ==========================================
# COMPUTER CONTROL
# ==========================================

SCREENSHOT_DIR = PROJECT_DIR / "screenshots"

SCREEN_MAX_WIDTH = 1280
SCREEN_MAX_HEIGHT = 800

MOUSE_ENABLED = True

KEYBOARD_ENABLED = True

SCREEN_ENABLED = True

# ==========================================
# SERVICE
# ==========================================

SERVICE_NAME = "KZAgentService"

AUTO_START = False

BACKGROUND_MODE = "service"

# ==========================================
# LOGGING
# ==========================================

LOG_DIR = PROJECT_DIR / "logs"

LOG_LEVEL = "INFO"

# ==========================================
# DIRECTORY INITIALIZATION
# ==========================================

for directory in (
    DATA_DIR,
    TASK_MEMORY_DIR,
    SCREENSHOT_DIR,
    LOG_DIR
):
    directory.mkdir(parents=True, exist_ok=True)
