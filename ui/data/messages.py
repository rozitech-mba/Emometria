"""Plain-language messages of the Run screen (specification Sections 6.3 and 7).

Every failure message says what happened, what the program did and what the
user should do. Raw exception text never reaches the main view; it stays in the
technical log.
"""

from __future__ import annotations

import re

COND = {1: "C1", 2: "C2", 3: "C3", 4: "C4"}


def money(v) -> str:
    return "not available" if v is None else f"${v:,.2f}"


def rate_limited(wait: int) -> str:
    return (f"The provider asked us to slow down (HTTP 429). Waiting {wait} seconds, then continuing. "
            "Nothing for you to do.")


def provider_retry(code, wait: int) -> str:
    what = f"The provider returned an error (HTTP {code})" if code else "The provider returned an error"
    return (f"{what}. Waiting {wait} seconds, then trying again. Nothing for you to do unless this keeps happening.")


def call_failed(reason: str) -> str:
    return (f"A call failed after three attempts: {reason}. The run paused by itself; every answer before it is "
            "saved. Check the internet connection, the API key and the provider's status page, then press Resume. "
            "Stop ends the run and keeps what is saved.")


def ceiling_pause(spent, ceiling) -> str:
    return (f"Spending reached {money(spent)} of the {money(ceiling)} ceiling (90 percent). The run paused by itself; "
            "every answer so far is saved. To continue, raise the ceiling in Setup and press Resume. "
            "Stop ends the run and keeps what is saved.")


def ceiling_still_reached(spent, ceiling) -> str:
    return (f"The run cannot continue: {money(spent)} is already 90 percent or more of the {money(ceiling)} ceiling. "
            "Nothing was sent. Raise the ceiling in Setup, then press Resume.")


def cell_progress(country: str, condition: int, n: int, total: int, invalid: int, practice: bool = False) -> str:
    if practice:   # E3: placeholder answers of a practice run are never reported as replies of a model
        return (f"{country}, {COND.get(condition, condition)}: {n:,} of {total:,} scenarios went through the process. "
                "Practice run, no model was called.")
    tail = "all valid" if invalid == 0 else f"{invalid} invalid {'reply' if invalid == 1 else 'replies'}"
    return f"{country}, {COND.get(condition, condition)}: {n:,} of {total:,} scenarios answered, {tail}."


def cell_saved(country: str, condition: int, n: int, total: int, rel_path: str) -> str:
    return f"{country}, {COND.get(condition, condition)} finished: {n:,} of {total:,}. Saved to {rel_path}"


def cell_partial_saved(country: str, condition: int, n: int, total: int, rel_path: str) -> str:
    return (f"{country}, {COND.get(condition, condition)}: {n:,} of {total:,} saved to {rel_path}. "
            "The rest is asked when you run again.")


def cell_skipped_complete(country: str, condition: int, total: int) -> str:
    return f"{country}, {COND.get(condition, condition)} is already complete ({total:,} of {total:,}). Nothing to do."


def no_data_file(country: str, path: str) -> str:
    return (f"{country} was skipped: the scenario file {path} was not found. Nothing was sent for it. "
            "Check the data folder in Setup, Advanced.")


def unsaved_after_failure(n: int) -> str:
    return (f"{n} answers that arrived after the failed call were not written, so that the result file stays in "
            "scenario order. They are asked again when you run again.")


def stopped(saved: int) -> str:
    return f"Stopped by you. {saved:,} answers are saved; run again to continue from where it stopped."


def finished(calls: int, cost, dry: bool) -> str:
    if dry:
        return f"Practice run finished: {calls:,} scenarios went through the full process. No call was sent and nothing was spent."
    return f"Run finished: {calls:,} calls, {money(cost)} spent. The results are on the Results screen."


def describe_exception(e: BaseException) -> str:
    """A short plain description of an exception (no raw provider text)."""
    name = type(e).__name__
    code = getattr(e, "status_code", None)
    if code is None:
        resp = getattr(e, "response", None)
        code = getattr(resp, "status_code", None)
    if code is None:
        m = re.search(r"\((\d{3})\)", str(e))
        code = int(m.group(1)) if m else None
    known = {
        401: "the provider did not accept the API key (HTTP 401)",
        403: "the API key may not use this model (HTTP 403)",
        404: "the provider does not know this model (HTTP 404)",
        429: "the provider kept asking us to slow down (HTTP 429)",
        500: "the provider had an internal error (HTTP 500)",
        529: "the provider is overloaded (HTTP 529)",
    }
    if code in known:
        return known[code]
    if code:
        return f"the provider answered with an error (HTTP {code})"
    if "Connection" in name or "Timeout" in name:
        return "there was no connection to the provider"
    return f"an unexpected error ({name})"


_RATE = re.compile(r"Rate limited, waiting (\d+)s")
_RETRY = re.compile(r"API error(?: \((\d{3})\))?:.*retrying in (\d+)s", re.S)


def parse_runner_line(line: str):
    """Turn a line the 1.0.0 runner prints to stderr into (word, message), or None."""
    m = _RATE.search(line)
    if m:
        return "WAITED", rate_limited(int(m.group(1)))
    m = _RETRY.search(line)
    if m:
        code = m.group(1)
        if not code:
            c = re.search(r"Error code: (\d{3})", line)
            code = c.group(1) if c else None
        return "RETRIED", provider_retry(code, int(m.group(2)))
    return None
