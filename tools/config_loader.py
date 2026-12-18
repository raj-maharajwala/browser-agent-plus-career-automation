"""Shared paths and config loading for the tools."""
from pathlib import Path
import os
import yaml

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config"
PROGRESS = ROOT / "progress" / "job_apply_automation"
PROFILE = CONFIG / "profile.local.yaml"
CREDENTIALS = CONFIG / "credentials.local.yaml"


def load_yaml(path: Path) -> dict:
    if not path.exists():
        raise SystemExit(f"missing {path.relative_to(ROOT)}: copy the matching *.example.yaml and fill it in")
    return yaml.safe_load(path.read_text()) or {}


def apify_token() -> str:
    from dotenv import load_dotenv
    load_dotenv(CONFIG / ".env")
    token = os.environ.get("APIFY_TOKEN")
    if not token:
        raise SystemExit("APIFY_TOKEN is not set: add it to config/.env (see config/env.example)")
    return token
