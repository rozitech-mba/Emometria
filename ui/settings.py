"""
Settings store of the interface.

Keys are stored as in 1.0.0 (QSettings "Emometria"/"Emometria", the same key
names), so an existing installation keeps its keys and folders. New keys of 1.1
are added next to them. Setting EMOMETRIA_SETTINGS_FILE points the store at an
INI file instead; tests and the screenshot tool use it so that they never read
or change the user's real settings.

API keys are read here and handed to the run engine only; they are never shown,
logged or exported.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from PySide6.QtCore import QSettings

import config as cfg
from ui.data import APP_DIR

# 1.0.0 keys
PROVIDER = "provider"
API_KEY = "api_key"
OPENROUTER_KEY = "openrouter_api_key"
OPENROUTER_MODEL = "openrouter_model"
PARALLEL = "parallel_requests"
DATA_DIR = "data_dir"
PROMPTS_DIR = "prompts_dir"
OUTPUT_DIR = "output_dir"
VIZ_DIR = "viz_dir"
# 1.1 keys
START_MODE = "start_mode"                  # archive | practice | live
ANTHROPIC_MODEL = "anthropic_model"
CEILING = "spend_ceiling_usd"
RESULTS_DIR = "archive_results_dir"        # folder of the Study 1 archive (read only)
OPENROUTER_PRICING = "openrouter_model_pricing"   # JSON {"model": id, "prompt": .., "completion": ..}
PROMPT_SET = "prompt_set"                  # "" = archived prompts
LAST_EXPORT = "last_export_marker"
KEY_STATUS = "key_status"                  # JSON {"anthropic": "works"|"rejected"|"not set", ...}

START_MODES = ("archive", "practice", "live")


def defaults() -> dict:
    return {
        PROVIDER: "anthropic",
        OPENROUTER_MODEL: "No model selected",
        PARALLEL: 1,
        DATA_DIR: str(APP_DIR / "data"),
        PROMPTS_DIR: str(APP_DIR / "prompts"),
        OUTPUT_DIR: str(APP_DIR / "runs"),       # Section 10 item 1: was results/
        VIZ_DIR: str(APP_DIR / "visuals"),
        START_MODE: "archive",
        ANTHROPIC_MODEL: cfg.DEFAULT_MODEL,
        CEILING: "",
        RESULTS_DIR: str(APP_DIR / "results"),
        PROMPT_SET: "",
    }


def store() -> QSettings:
    path = os.environ.get("EMOMETRIA_SETTINGS_FILE")
    if path:
        return QSettings(path, QSettings.IniFormat)
    return QSettings("Emometria", "Emometria")


def get(key: str, default=None):
    if default is None:
        default = defaults().get(key, "")
    value = store().value(key, default)
    return default if value is None else value


def set(key: str, value) -> None:  # noqa: A001 (mirrors QSettings)
    s = store()
    s.setValue(key, value)
    s.sync()


def get_json(key: str, default=None):
    raw = get(key, "")
    if not raw:
        return default
    try:
        return json.loads(raw)
    except (TypeError, ValueError):
        return default


def set_json(key: str, value) -> None:
    set(key, json.dumps(value, sort_keys=True))


def path(key: str) -> Path:
    return Path(str(get(key)))


def clean_key(key) -> str:
    """API keys never contain spaces or line breaks; a pasted key often does (an HTTP header cannot carry them)."""
    return "".join(str(key or "").split())


def api_key(provider: str) -> str:
    """The stored key, or the environment variable as in 1.0.0, without spaces or line breaks. Never displayed."""
    if provider == "openrouter":
        return clean_key(get(OPENROUTER_KEY, "")) or clean_key(os.environ.get("OPENROUTER_API_KEY", ""))
    return clean_key(get(API_KEY, "")) or clean_key(os.environ.get("ANTHROPIC_API_KEY", ""))


def ceiling():
    """The spending ceiling in USD, or None when not set or not a positive number."""
    raw = str(get(CEILING, "") or "").strip().replace("$", "").replace(",", "")
    try:
        value = float(raw)
    except ValueError:
        return None
    return value if value > 0 else None


def current_model() -> dict:
    """{"provider", "model"} as the run engine uses it (1.0.0 _get_provider_config, without the key)."""
    provider = str(get(PROVIDER))
    if provider == "openrouter":
        return {"provider": "openrouter", "model": str(get(OPENROUTER_MODEL))}
    return {"provider": "anthropic", "model": str(get(ANTHROPIC_MODEL))}


def output_dir() -> str:
    """The folder for new runs: the stored one, or runs/ of this application when the stored one is guarded.

    The fallback is not written back: the settings store is shared with other copies of the application
    (for example a 1.0.0 window of another checkout), whose setting must not change behind its back.
    """
    from ui.data.guard import is_protected
    stored = str(get(OUTPUT_DIR))
    return defaults()[OUTPUT_DIR] if is_protected(stored) else stored
