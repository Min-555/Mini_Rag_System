from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SRC_DIR.parent

DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
INDEX_DIR = DATA_DIR / "index"
INDEX_FILE = INDEX_DIR / "index.json"

FRONTEND_DIR = SRC_DIR / "frontend"
FRONTEND_TEMPLATES_DIR = FRONTEND_DIR / "templates"
FRONTEND_STATIC_DIR = FRONTEND_DIR / "static"
