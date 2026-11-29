"""
Settings store of the interface.

The 1.1 interface has its own store (QSettings "Emometria"/"Emometria 1.1"),
separate from the 1.0.0 store (QSettings "Emometria"/"Emometria"), which other
copies of the application may still use. On the first start, when its own store
is empty and a 1.0.0 store exists, it imports once the two API keys, the
provider, the OpenRouter model and the number of parallel requests, and nothing
else: the folders (data, prompts, new runs, figure files, the Study 1 archive)
always default to folders of this application's own checkout. The 1.0.0 store
is only ever read, never written.

EMOMETRIA_SETTINGS_FILE points the store at an INI file, and
EMOMETRIA_LEGACY_SETTINGS_FILE the 1.0.0 store; tests and the screenshot tool use
them, so they never read or change the user's real settings. When
EMOMETRIA_SETTINGS_FILE is set and EMOMETRIA_LEGACY_SETTINGS_FILE is not, no
1.0.0 store is consulted at all.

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


STORE_APP = "Emometria 1.1"
LEGACY_APP = "Emometria"
IMPORT_KEYS = (API_KEY, OPENROUTER_KEY, PROVIDER, OPENROUTER_MODEL, PARALLEL)   # A1: the only keys imported
IMPORTED_MARKER = "imported_from_1_0_0"


def store() -> QSettings:
    path = os.environ.get("EMOMETRIA_SETTINGS_FILE")
    if path:
        return QSettings(path, QSettings.IniFormat)
    return QSettings("Emometria", STORE_APP)


def legacy_store():
    """The 1.0.0 store, opened for reading only (None when tests use their own store without a 1.0.0 one)."""
    path = os.environ.get("EMOMETRIA_LEGACY_SETTINGS_FILE")
    if path:
        return QSettings(path, QSettings.IniFormat) if Path(path).is_file() else None
    if os.environ.get("EMOMETRIA_SETTINGS_FILE"):
        return None
    return QSettings("Emometria", LEGACY_APP)


def import_from_1_0_0() -> list:
    """Import the keys of IMPORT_KEYS once, when this store is empty and a 1.0.0 store has any of them.

    Returns the keys imported. The 1.0.0 store is read with value() only; nothing is written to it.
    """
    own = store()
    if own.allKeys():
        return []
    old = legacy_store()
    if old is None:
        return []
    found = {k: old.value(k) for k in IMPORT_KEYS if old.contains(k)}
    if not found:
        return []
    for k, v in found.items():
        own.setValue(k, clean_key(v) if k in (API_KEY, OPENROUTER_KEY) else v)
    from datetime import datetime, timezone
    own.setValue(IMPORTED_MARKER, datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    own.sync()
    return sorted(found)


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


def model_chosen() -> bool:
    return str(current_model()["model"] or "") not in ("", "No model selected", "None")
