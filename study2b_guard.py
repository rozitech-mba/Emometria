"""
Emometria, Study 2b rules for the runner and the analysis (docs/STUDY2B_PROTOCOL.md version 1.1).

Kept apart from run_study2.py so that the Study 2 code paths stay as they were at v1.1.0-rc5:

- model_config(study_id, model, arm): the Study 2b entry "<model>@<arm>" for the Study 2b study ids,
  the Study 2 table otherwise.
- decoding_for(...): a Study 2b entry's decoding with its output limit (protocol Section 3.4).
- output_limit_problems(...): the pilot accepts one rung of the ladder 2048 to 16384; the research run
  accepts only the limit frozen for the model in docs/STUDY2B_FREEZE.md (the same in both arms).
- arm_problems(...), size_recorded(...): the reasoning arm and the size of arm High (protocol 3.2),
  chosen at run time like the ceilings and recorded in the run manifest.
- pilot_half_limit(...): the pilot pass stops at the first call that uses more than half of the limit.
- refuse_study2_paths(...): a Study 2b command never reads or writes a path of a Study 2 study
  (S2-PILOT, S2-2026), in this checkout or any other.
- is_pilot(study_id): the pilot rules (shared spend limit, 3 consecutive transport failures) apply to
  S2-PILOT and S2B-PILOT alike.
"""

from __future__ import annotations

import re
from pathlib import Path

import study2_config as s2cfg

REPO_ROOT = Path(__file__).resolve().parent
FREEZE_FILE_2B = REPO_ROOT / s2cfg.STUDY2B_FREEZE_FILE
STUDY2_REQUEST_TIMEOUT_S = 120  # the Study 2 value in study2_providers, unchanged for the Study 2 ids


class Study2PathRefused(RuntimeError):
    """A Study 2b command was given a path that belongs to a Study 2 study."""


def is_study2b(study_id: str) -> bool:
    return study_id in s2cfg.STUDY2B_IDS


def is_pilot(study_id: str) -> bool:
    return study_id in (s2cfg.PILOT_STUDY_ID, s2cfg.STUDY2B_PILOT_ID)


def entry_key(model: str, arm) -> str:
    return f"{model}@{arm}"


def model_config(study_id: str, model: str, arm=None):
    """The configuration of a model (Study 2) or of a model and arm (Study 2b); None if unknown."""
    if is_study2b(study_id):
        return s2cfg.STUDY2B_ENTRIES.get(entry_key(model, arm))
    return s2cfg.MODELS.get(model)


def decoding_for(study_id: str, model_cfg: dict, output_limit) -> dict:
    """The decoding sent and recorded. Study 2 models: their frozen decoding, unchanged."""
    decoding = model_cfg.get("decoding") or {}
    if not is_study2b(study_id):
        return decoding
    return {"temperature": decoding.get("temperature"), "max_tokens": output_limit,
            "extra": dict(decoding.get("extra") or {})}


def request_timeout(study_id: str) -> int:
    return s2cfg.STUDY2B_REQUEST_TIMEOUT_S if is_study2b(study_id) else STUDY2_REQUEST_TIMEOUT_S


_LIMIT_LINE = re.compile(r"^\s*[-*]?\s*Frozen output limit\s+`([^`]+)`\s*:\s*(\d+)\s*$")


def frozen_output_limits(freeze_file: Path = FREEZE_FILE_2B) -> dict:
    """{model id: limit} from lines 'Frozen output limit `<model>`: <tokens>' of the Study 2b freeze file."""
    p = Path(freeze_file)
    if not p.is_file():
        return {}
    out = {}
    for line in p.read_text(encoding="utf-8").splitlines():
        m = _LIMIT_LINE.match(line)
        if m:
            out[m.group(1)] = int(m.group(2))
    return out


def output_limit_problems(study_id: str, model: str, output_limit, freeze_file: Path = FREEZE_FILE_2B) -> list:
    if not is_study2b(study_id):
        if output_limit is not None:
            return ["--output-limit is used only by the Study 2b study ids; Study 2 models keep their frozen limit."]
        return []
    if output_limit not in s2cfg.STUDY2B_OUTPUT_LIMITS:
        return [f"Study 2b needs --output-limit, one of {', '.join(map(str, s2cfg.STUDY2B_OUTPUT_LIMITS))} "
                f"(protocol Section 3.4); got {output_limit}."]
    if study_id == s2cfg.STUDY2B_RESEARCH_ID:
        frozen = frozen_output_limits(freeze_file).get(model)
        if frozen is None:
            return [f"No frozen output limit for {model} in {s2cfg.STUDY2B_FREEZE_FILE}; the pilot freezes it "
                    f"before the research run."]
        if frozen != output_limit:
            return [f"--output-limit {output_limit} differs from the limit frozen for {model} ({frozen})."]
    return []


def arm_problems(study_id: str, arm, size, replicate: int, contexts, conditions) -> list:
    """The reasoning arm and the size of arm High (protocol 3.2)."""
    if not is_study2b(study_id):
        bad = [f for f, v in (("--arm", arm), ("--arm-high-size", size)) if v is not None]
        return [f"{', '.join(bad)} is used only by the Study 2b study ids."] if bad else []
    if arm not in s2cfg.STUDY2B_ARMS:
        return [f"Study 2b needs --arm, one of {', '.join(s2cfg.STUDY2B_ARMS)} (protocol Section 3.2); got {arm}."]
    if study_id == s2cfg.STUDY2B_PILOT_ID or arm == "low":
        if size is not None:
            return ["--arm-high-size applies to arm High of S2B-2026 only (arm Low always runs the full design; "
                    "the pilot has its own design)."]
        return []
    if size not in s2cfg.STUDY2B_ARM_HIGH_SIZES:
        return [f"Arm High of S2B-2026 needs --arm-high-size, one of {', '.join(s2cfg.STUDY2B_ARM_HIGH_SIZES)} "
                f"(set by the PI after the pilot)."]
    problems = []
    if size in ("rep1", "primary") and replicate != 1:
        problems.append(f"Arm High at size {size} runs replicate 1 only.")
    if size == "primary":
        extra_ctx = [c for c in contexts if c not in s2cfg.STUDY2B_CUE_CONTEXTS]
        extra_codes = [c for c in conditions if c not in s2cfg.STUDY2B_PRIMARY_CODES]
        if extra_ctx:
            problems.append(f"Arm High at size primary runs the five cue contexts only, not {', '.join(extra_ctx)}.")
        if extra_codes:
            problems.append(f"Arm High at size primary runs {', '.join(s2cfg.STUDY2B_PRIMARY_CODES)} only, "
                            f"not {', '.join(extra_codes)}.")
    return problems


def size_recorded(study_id: str, arm, size):
    """The size written into the run manifest: None outside S2B-2026, 'full' for arm Low."""
    if study_id != s2cfg.STUDY2B_RESEARCH_ID:
        return None
    return "full" if arm == "low" else size


def pilot_half_limit(study_id: str, rec: dict, decoding: dict) -> bool:
    """True when a Study 2b pilot call used more than half of the output limit (the pass stops)."""
    if study_id != s2cfg.STUDY2B_PILOT_ID or rec.get("transport_failure"):
        return False
    used = (rec.get("usage") or {}).get("output_tokens") or 0
    return used > (decoding.get("max_tokens") or 0) / 2


def refuse_study2_paths(study_id: str, paths) -> None:
    """Raise Study2PathRefused when a Study 2b command names a path inside a Study 2 study folder.

    A path is refused when, after resolving symlinks and '..', any of its parts is a Study 2 study id.
    """
    if not is_study2b(study_id):
        return
    for raw in paths:
        if raw is None:
            continue
        resolved = Path(raw).expanduser().resolve()
        parts = set(resolved.parts) | set(Path(raw).expanduser().parts)
        hit = sorted(parts & set(s2cfg.STUDY_IDS))
        if hit:
            raise Study2PathRefused(
                f"Refused: {raw} lies in a Study 2 folder ({hit[0]}). A Study 2b command never reads or "
                f"writes Study 2 data. Use the Study 2b folders under study2_runs/ of the study2b worktree.")
