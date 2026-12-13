"""
Emometria, the project bundle: everything about a study or a run in one zip file
(docs/ui/UI_REDESIGN_SPEC.md Section 6.6).

    python export_bundle.py --scope study1 --out ~/Desktop
    python export_bundle.py --scope latest-run --out ~/Desktop --runs-dir runs
    python export_bundle.py --scope all --out ~/Desktop --results-dir /path/to/results

Inside the zip:

    README.pdf            what is inside, how it was produced, how to cite
    results/              raw model answers, the record files as they are
    tables/results.xlsx   every table, one sheet each, first sheet "About"
    tables/csv/           the same tables as CSV
    figures/              every chart as PNG (300 dpi), SVG and PDF
    report/report.pdf     findings, intervals and tests
    report/report.docx    the same report as a Word file
    prompts/              the prompts as sent (Study 1 archive prompts checked against study1_manifest.json)
    run_record.json       models, decoding, dates, counts, cost where recorded, version, data hashes
    DATA_NOTICE.md        the notice of the repository
    checksums.txt         SHA-256 of every file in the zip

Rules: no key, no settings store, no .env and no path outside the application
folder ever enters the bundle; the repository's redaction check
(run_study2.redact) runs over every text file before the zip is closed, and the
build fails with a clear message when it finds anything. The same inputs give
byte-identical tables and identical checksums for results/, tables/ and prompts/;
the SVG charts under figures/ are equal to the sixth decimal of their numbers
(docs/ui/DECISIONS_LOG.md, decision 14). This module uses no Qt itself; the two PDF files
are made with Qt (QTextDocument and QPdfWriter) through ui/pdf.py.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from __about__ import APP_NAME, VERSION  # noqa: E402

SCOPES = {
    "study1": "Study 1 archive",
    "latest-run": "The latest run",
    "study2": "Study 2",
    "study2b": "Study 2b",
    "all": "Everything in this workspace",
}
STUDY2_KINDS = ("study2", "study2b")
TEXT_SUFFIXES = {".json", ".csv", ".md", ".txt", ".svg", ".yaml", ".yml", ".html"}
ZIP_TIME = (2026, 1, 1, 0, 0, 0)


class BundleError(RuntimeError):
    """The bundle was not written; the message says why and what to do."""


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def bundle_name(scope: str, now: datetime = None) -> str:
    now = now or datetime.now()
    return f"emometria_project_{scope}_{now:%Y%m%d-%H%M}.zip"


# ---------------------------------------------------------------------------
# Sources
# ---------------------------------------------------------------------------
def collect_sources(scope: str, results_dir, runs_dir, app_dir: Path = APP_DIR) -> list:
    """The results sources of a scope (ui.data.results source dicts), in a fixed order."""
    from ui.data.results import sources
    all_sources = sources(results_dir, runs_dir, app_dir)
    archive = [s for s in all_sources if s["kind"] == "archive" and s["available"]]
    runs = [s for s in all_sources if s["kind"] == "run"]
    s2 = [s for s in all_sources if s["kind"] == "study2" and s["available"]]
    s2b = [s for s in all_sources if s["kind"] == "study2b" and s["available"]]
    if scope == "study1":
        if not archive:
            raise BundleError(f"No Study 1 results were found in {_show(results_dir)}. Nothing was written. Choose the "
                              "archive folder (Setup, Advanced) and try again.")
        return archive
    if scope == "latest-run":
        if not runs:
            raise BundleError(f"No run was found in {_show(runs_dir)}. Nothing was written. Make a run first.")
        return runs[:1]
    if scope == "study2":
        if not s2:
            raise BundleError("The Study 2 analysis does not exist yet (analysis_study2/S2-2026/). Nothing was written.")
        return s2
    if scope == "study2b":
        if not s2b:
            raise BundleError("The Study 2b analysis is not there (analysis_study2/S2B-2026/). Nothing was written.")
        return s2b
    found = archive + runs + s2 + s2b
    if not found:
        raise BundleError("There are no results in this workspace yet. Nothing was written.")
    return found


def _show(path) -> str:
    from ui.data.paths import show
    return show(path)


def source_prefixes(sources_) -> dict:
    """{source key: prefix}, allocated once for the whole export, every prefix distinct: two runs of one model
    would otherwise share a prefix and overwrite each other's files (Codex review of 1.1.0, section 3)."""
    out, seen = {}, set()
    for src in sources_:
        base = _source_prefix(src, len(sources_))
        p, k = base, 2
        while p and p in seen:                 # same length as the base, so no sheet name grows past 31
            p = base[:len(base) - len(str(k)) - 1] + f"_{k}"
            k += 1
        seen.add(p)
        out[src["key"]] = p
    return out


def _source_prefix(src, n_sources: int) -> str:
    """A short prefix, so that a sheet name stays within 31 characters (round 2, F2)."""
    if n_sources == 1:
        return ""
    if src["kind"] in STUDY2_KINDS:
        return ""                         # the sheet names of Study 2 and Study 2b carry s2_ and s2b_ already
    if src["kind"] == "archive":
        return "s1"
    from ui.data.contexts import sheet_model
    return "run_" + "_".join(sheet_model(m) for m in src["models"])[:8]


def closed_study_records(src):
    """The folder that holds the run folders of a closed study, where a reader unzips its record package: the
    repository's study2_runs/<study id>/ or, for Study 2b, emometria_S2B-2026_independent_check/records/<study id>/
    (Codex review of 1.1.0, section 3). None if neither holds a run."""
    study_id = Path(src["root"]).name
    app = Path(src.get("app") or APP_DIR)
    for root in (app / "study2_runs", app / f"emometria_{study_id}_independent_check" / "records"):
        if any((root / study_id).glob("run-*/")):
            return root / study_id
    return None


def _record_files(src) -> list:
    """(absolute path, path inside results/) of every raw record file of a source."""
    root = Path(src["root"])
    out = []
    if src["kind"] in STUDY2_KINDS:
        study_id = root.name                                    # S2-2026 or S2B-2026
        runs_root = closed_study_records(src)
        if runs_root is not None:
            for f in sorted(runs_root.rglob("*.json")):
                out.append((f, f"{src['kind']}/{f.relative_to(runs_root).as_posix()}"))
        for f in sorted(root.rglob("*")):
            if f.is_file() and f.suffix in (".csv", ".json", ".md"):
                out.append((f, f"{src['kind']}_analysis/{f.relative_to(root).as_posix()}"))
        return out
    for m in src["models"]:
        for f in sorted((root / m).glob("*_condition*.json")):
            out.append((f, f"{m}/{f.name}"))
    return out


# ---------------------------------------------------------------------------
# Parts
# ---------------------------------------------------------------------------
def write_results(sources_, dest: Path, progress=None) -> list:
    dest.mkdir(parents=True, exist_ok=True)
    out = []
    for src in sources_:
        prefix = source_prefixes(sources_)[src["key"]]
        for f, rel in _record_files(src):
            target = dest / (f"{prefix}/{rel}" if prefix else rel)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, target)        # the record files as they are, byte for byte
            out.append(target)
    return out


# The end of collection of each closed study: the last ended_utc of the run manifests (S2-2026: 2026-11-30T13:06Z,
# S2B-2026: 2026-12-08T10:33Z); used when the records are not on the computer.
COLLECTION_ENDED = {"S2-2026": "2026-11-30", "S2B-2026": "2026-12-08"}


def closed_study_date(src) -> str:
    """The date a closed study's collection ended, from its run manifests where present (Codex review of 1.1.0)."""
    records = closed_study_records(src)
    ends = []
    for m in sorted(records.glob("run-*/run_manifest.json")) if records is not None else []:
        man = json.loads(m.read_text(encoding="utf-8"))
        ends += [i["ended_utc"] for i in man.get("invocations") or [] if i.get("ended_utc")]
    return max(ends)[:10] if ends else COLLECTION_ENDED.get(Path(src["root"]).name, "")


def data_date(sources_) -> str:
    """The date of the data, so the tables do not change with the export day: for a closed study the end of its
    collection, otherwise the latest modification of a record file."""
    latest, dates = 0.0, []
    for src in sources_:
        if src["kind"] in STUDY2_KINDS:
            dates.append(closed_study_date(src))
            continue
        for f, _ in _record_files(src):
            latest = max(latest, f.stat().st_mtime)
    if latest:
        dates.append(datetime.fromtimestamp(latest, tz=timezone.utc).strftime("%Y-%m-%d"))
    return max((d for d in dates if d), default="")


def write_tables_and_figures(sources_, dest: Path, progress=None, print_quality=True, cache_dir=None):
    from ui.charts.export import build_all
    from ui.data import tables as TB
    from ui.data.results import ResultsData
    all_tables = []
    datas = []
    for src in sources_:
        if src["kind"] in STUDY2_KINDS:
            continue
        d = ResultsData(src, cache_dir)
        datas.append(d)
        res = build_all(d, dest, progress, prefix=source_prefixes(sources_)[src["key"]],
                        png_dpi=300 if print_quality else 96, write_workbook=False)
        all_tables += res["tables"]
    for src in sources_:
        if src["kind"] in STUDY2_KINDS:
            all_tables += study2_outputs(src, dest, ("png", "svg", "pdf"), 300 if print_quality else 96)
    (dest / "tables").mkdir(parents=True, exist_ok=True)
    TB.write_xlsx(all_tables, dest / "tables" / "results.xlsx", about=_about(sources_, datas), index=True)
    return datas, all_tables


def _footer(datas, sources_) -> str:
    """E2: version, study, date of the data on every report page."""
    studies = ", ".join(dict.fromkeys("Study 1" if s["kind"] == "archive" else s["label"] for s in sources_))
    return f"{APP_NAME} {VERSION}, {studies}, {data_date(sources_)}"


def closed_study_runs(src) -> list:
    """The runs of a closed study (Study 2 or Study 2b) as its registered conditions.csv lists them, each with
    its model, arm (Study 2b), role and the decoding of that run's frozen configuration (Codex review of 1.1.0,
    section 3: the record of a Study 2b bundle names the six Study 2b runs, not the Study 2 models)."""
    import csv
    import study2_config as s2cfg
    import study2b_guard as s2b
    rows, seen = [], set()
    path = Path(src["root"]) / "conditions.csv"
    if not path.is_file():
        return rows
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            key = (r["run_id"], r["model_id"])
            if key not in seen:
                seen.add(key)
                rows.append(r)
    out = []
    for r in rows:
        model, run_id = r["model_id"], r["run_id"]
        if src.get("study") == "S2B":
            arm = "high" if run_id.endswith("-high") else ("low" if run_id.endswith("-low") else None)
            cfg = s2b.model_config(s2cfg.STUDY2B_RESEARCH_ID, model, arm) or {}
            decoding = s2b.decoding_for(s2cfg.STUDY2B_RESEARCH_ID, cfg, s2b.frozen_output_limits().get(model))
            label = f"{model}, arm {str(arm).capitalize()}"
        else:
            arm, decoding, label = None, (s2cfg.MODELS.get(model) or {}).get("decoding"), model
        out.append({"run_id": run_id, "model_id": model, "arm": arm, "label": label, "role": r["role"],
                    "decoding": decoding})
    return out


def _about(sources_, datas) -> dict:
    """The About sheet of the bundle workbook: the fields of the Results downloads (F1), for every source."""
    from ui.charts.export import about_sheet
    from ui.data.contexts import model_id
    about = about_sheet(datas[0]) if datas else {}
    about.update({"Source": ", ".join(s["label"] for s in sources_), "Application": f"{APP_NAME} {VERSION}",
                  "Made with": "export_bundle.py", "Date": data_date(sources_),
                  "Models": ", ".join(dict.fromkeys([model_id(m) for d in datas for m in d.models]
                                                    + [r["label"] for s in sources_ if s["kind"] in STUDY2_KINDS
                                                       for r in closed_study_runs(s)]))})
    return about


def write_prompts(dest: Path, prompts_dir, include_study2: bool, sources_=None) -> list:
    """The prompts as sent (Codex review of 1.1.0, section 3). For the Study 1 archive: its 12 system prompts from
    the repository's prompts/, each checked against study1_manifest.json, never the active (possibly edited) set.
    For a new run: the active set, under active_set/ with a note, because a run does not keep a copy of its prompt
    files. Then the user-message templates of C1 to C4 and (for Study 2) the built Study 2 prompts with their
    manifest."""
    from run_experiment import CLASSIFICATION_INSTRUCTION, build_request
    from ui.data.contexts import CONTEXTS
    from ui.data.prompts import STUDY1_FILES
    kinds = {s["kind"] for s in sources_} if sources_ is not None else {"run"}
    dest.mkdir(parents=True, exist_ok=True)
    out = []
    if "archive" in kinds:
        manifest = json.loads((APP_DIR / "study1_manifest.json").read_text(encoding="utf-8"))["files"]
        for name in STUDY1_FILES:
            f = APP_DIR / "prompts" / name
            if not f.is_file() or sha256(f) != manifest.get(f"prompts/{name}"):
                raise BundleError(f"prompts/{name} does not match study1_manifest.json; the Study 1 prompts were "
                                  f"not exported")
            shutil.copyfile(f, dest / name)
            out.append(dest / name)
    if "run" in kinds:
        sub = dest / "active_set"
        sub.mkdir(exist_ok=True)
        for name in STUDY1_FILES:
            f = Path(prompts_dir) / name
            if f.is_file():
                shutil.copyfile(f, sub / name)
                out.append(sub / name)
        (sub / "NOTE.txt").write_text(
            "The system prompts of the prompt set that was active when this bundle was made "
            f"({_rel(prompts_dir)}). A run does not keep a copy of its prompt files: these are the prompts a new run "
            "sent only if the set was not edited after the run.\n", encoding="utf-8")
        out.append(sub / "NOTE.txt")
    if kinds & {"archive", "run"}:                      # the Study 1 user messages, built by the code
        lines = ["User messages as sent by the Study 1 runner (run_experiment.build_request); <scenario> stands for "
                 "the scenario text.", "", f"Classification instruction:\n{CLASSIFICATION_INSTRUCTION}", ""]
        for c in CONTEXTS:
            for k in (1, 2):
                req = build_request(k, c["key"], "<scenario>", c["country_in_prompt"], {})
                lines += [f"C{k}, {c['country']}:", req["messages"][0]["content"], ""]
        lines += ["C3 and C4 send the system prompt file of the context (<prefix>_uncited.txt, <prefix>_cited.txt) "
                  "and the C1 user message."]
        (dest / "user_messages.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        out.append(dest / "user_messages.txt")
    if include_study2:
        s2 = APP_DIR / "prompts" / "study2"
        (dest / "study2").mkdir(exist_ok=True)
        for f in sorted(s2.glob("*_s2*.txt")) + [s2 / "PROMPT_MANIFEST.json"]:
            if f.is_file():
                shutil.copyfile(f, dest / "study2" / f.name)
                out.append(dest / "study2" / f.name)
    return out


def run_record(sources_, results_dest: Path, include_cost: bool, prompts_dir) -> dict:
    """Model identifiers, decoding settings, dates, counts, cost where recorded, version, data hashes."""
    import config as cfg
    from run_experiment import read_json
    from study2_config import MODELS
    record = {"application": f"{APP_NAME} {VERSION}", "made_with": "export_bundle.py",
              "exported_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
              "sources": [], "prompts_folder": _rel(prompts_dir)}
    for src in sources_:
        entry = {"label": src["label"], "kind": src["kind"], "models": []}
        if src.get("practice"):
            from ui.data.runs import PRACTICE_LABEL
            entry["practice_run"] = PRACTICE_LABEL
        if src["kind"] not in STUDY2_KINDS:
            for m in src["models"]:
                files, counts, tokens = [], {}, {"input": 0, "output": 0, "cache_write": 0, "cache_read": 0}
                mtimes = []
                for f, rel in _record_files({**src, "models": [m]}):
                    recs = read_json(f)
                    counts[f.name] = len(recs)
                    mtimes.append(f.stat().st_mtime)
                    for r in recs:
                        u = r.get("usage") or {}
                        tokens["input"] += u.get("input_tokens", 0) or 0
                        tokens["output"] += u.get("output_tokens", 0) or 0
                        tokens["cache_write"] += u.get("cache_creation_input_tokens", 0) or 0
                        tokens["cache_read"] += u.get("cache_read_input_tokens", 0) or 0
                    files.append({"file": rel, "records": len(recs), "sha256": sha256(f)})
                model_id = m.replace("--", "/", 1)
                info = {"folder": m, "model_id": model_id,
                        "decoding": {"temperature": cfg.TEMPERATURE, "max_tokens": cfg.MAX_TOKENS,
                                     "note": "Study 1 runner settings (config.py)"},
                        "records": sum(counts.values()), "files": files}
                if include_cost:
                    info["dates"] = {"first_file_written_utc": _iso(min(mtimes)) if mtimes else None,
                                     "last_file_written_utc": _iso(max(mtimes)) if mtimes else None}
                    info["tokens"] = tokens
                    info["cost_usd"] = None
                    info["cost_note"] = ("not recorded: the record files hold token usage only (tokens above); a cost "
                                         "from today's prices would be an estimate, so none is given")
                entry["models"].append(info)
        else:
            entry["analysis_folder"] = _rel(src["root"])
            entry["models"] = [{"run_id": r["run_id"], "model_id": r["model_id"], "arm": r["arm"], "role": r["role"],
                                "decoding": r["decoding"]} for r in closed_study_runs(src)]
        record["sources"].append(entry)
    return record


def _iso(ts):
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _rel(path) -> str:
    """A path relative to the application folder; never an absolute path outside it."""
    p = Path(path).resolve()
    try:
        return p.relative_to(APP_DIR.resolve()).as_posix()
    except ValueError:
        return Path(path).name + " (outside the application folder)"


def report_doc(datas, sources_) -> list:
    """Findings, intervals and tests for report.pdf and report.docx."""
    from ui import reports as RP
    from ui.charts import overview as OV
    from ui.charts import statistics as ST
    doc = [("h1", f"{APP_NAME}: findings, intervals and tests")] + RP.author_block() + \
          [("p", f"{APP_NAME} {VERSION}. Sources: {', '.join(s['label'] for s in sources_)}. Every number of Study 1 "
                 "and of a run is computed from its record files by the modules named in each section; every number "
                 "of Study 2 and Study 2b is a value of its registered tables in analysis_study2/, as shown on the "
                 "Results screen.")]
    for src in sources_:
        if src["kind"] in STUDY2_KINDS:
            doc += study2_report_blocks(src)
    for d in datas:
        doc.append(("h2", d.source["label"]))
        if d.is_study1():
            doc += [("p", "Headline contrasts: tools/study1_reference.py (cluster bootstrap 10,000, cluster swap "
                          "19,999, seed 42), as analysis_study2/STUDY1_REPRODUCTION.md.")] + \
                RP.tables(OV.table_contrasts(d)) + RP.tables(OV.table_germany(d))
        doc += RP.tables(OV.table_numbers(d))
        for m in d.models:
            s = d.stats(m)
            if s.get("empty"):
                continue
            doc += [("h2", f"Statistical tests: {d.name(m)} ({m.replace('--', '/', 1)})"), ("p", ST.NOTE_1_0)] + \
                RP.tables(ST.table_summary(d, m)) + RP.contrast_blocks(d, m)
    return doc


def study2_report_blocks(src) -> list:
    """The Results view of Study 2 or Study 2b as report blocks: each card's title, subtitle with its n, source
    line and screen table (W2_002 B4)."""
    from ui import reports as RP
    from ui.charts import study2 as C2
    from ui.charts.export import source_line, subtitle_for
    data = C2.Study2Source(src["root"], src.get("study"), src.get("app"))
    out = [("h2", f"{data.source['label']}: results of the registered analysis")]
    for spec in C2.specs(data):
        if "display" not in spec.extra:
            continue
        t = spec.extra["display"](data, None)
        out += [("h3", spec.title), ("p", subtitle_for(spec, data, None)), ("p", source_line(spec, data, None))]
        keep = next(i for i, c in enumerate(t.columns) if t.kinds.get(c))      # the label columns (model, arm, context)
        shown = t.display_rows()
        num = [bool(t.kinds.get(c)) for c in t.columns]
        block = []
        # Wide tables in blocks that fit the page of the PDF and of the Word file without breaking a number or a
        # word, each block repeating every label column.
        for j in range(keep, len(t.columns)):
            idx = list(range(keep)) + block + [j]
            if block and (len(idx) > RP.MAX_COLS or not RP.fits_word_page(
                    [t.columns[k] for k in idx], [[r[k] for k in idx] for r in shown], [num[k] for k in idx])):
                out.append(_block(t, list(range(keep)) + block))
                block = []
            block.append(j)
        out.append(_block(t, list(range(keep)) + block))
        contrast = next((c for c, tok in C2.TOKEN.items() if spec.id == f"s2b_rc_{tok}_table"), None)
        if contrast is not None:              # the protocol's marks, under the values table as on the screen
            out.append(("p", C2.reasoning_marks_line(data, contrast)))
    return out


def _block(t, idx):
    from dataclasses import replace
    return ("table", replace(t, columns=[t.columns[j] for j in idx], rows=[[r[j] for j in idx] for r in t.rows]))


def readme_doc(scope: str, sources_, options: dict) -> list:
    from ui.data import identity as I
    from ui.data.about import benchmark_citation, citation
    inside = [["README.pdf", "This file"], ["results/", "Raw model answers: the record files as they are"],
              ["tables/results.xlsx", "Every table, one sheet each; the first sheet is About"],
              ["tables/csv/", "The same tables as CSV"],
              ["figures/", "Every chart as PNG (" + ("300" if options.get("print_quality", True) else "96") +
               " dpi), SVG and PDF"],
              ["report/report.pdf, report/report.docx", "Findings, intervals and tests"],
              ["run_record.json", "Models, decoding, dates, counts, cost where recorded, version and data hashes"],
              ["DATA_NOTICE.md", "Licence terms of the data"], ["checksums.txt", "SHA-256 of every file"]]
    if options.get("include_prompts", True):
        inside.insert(6, ["prompts/", "The prompts as sent: the Study 1 archive prompts checked against "
                                      "study1_manifest.json, the built Study 2 prompts; for a new run the active "
                                      "set, in active_set/ with a note"])
    from ui.data.tables import Table
    return [("h1", f"{APP_NAME} project bundle"),
            ("p", f"Scope: {SCOPES[scope]}" + ("" if [s["label"] for s in sources_] == [SCOPES[scope]] else
                                                f" ({', '.join(s['label'] for s in sources_)})")
                  + f". Made by {APP_NAME} {VERSION} (export_bundle.py)."),
            ("h2", "What is inside"), ("table", Table("inside", "Inside", ["Path", "What"], inside)),
            ("h2", "How it was produced"),
            ("p", "The record files are copied unchanged. Tables and charts are computed from them by the analysis "
                  "modules of the release (analyse_results.py, visualize_results.py, statistical_analysis.py, "
                  "statistical_visualization.py, compare_models.py, tools/study1_reference.py); no number is typed "
                  "in. Every file is listed with its SHA-256 in checksums.txt, so a reader can confirm that nothing "
                  "was changed."),
            ("h2", "Author"), ("p", f"{I.AUTHOR}. {I.AFFILIATION_LINE}. {I.CREDENTIAL}. {I.DIRECTED}"),
            ("p", "Registrations: " + "; ".join(f"{s} {u}" for s, u in I.REGISTRATIONS) + "."),
            ("h2", "How to cite"), ("p", citation()), ("p", "Cite the benchmark separately: " + benchmark_citation()),
            ("p", "Scenario texts come from the CuLEmo dataset and keep their original terms (DATA_NOTICE.md).")]


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------
# W2_003, PI decision of 13 December 2026: prompts/study2/PROMPT_MANIFEST.json holds an absolute path of the computer
# it was built on (decisions_file). The file is attached to both OSF registrations and is therefore already public,
# no code reads that value, and the registered freeze of Study 2 requires the history to be published unchanged: it
# is published byte for byte. The home-folder check allows exactly this file, identified by the sha256 that the
# registrations cite; every other file is checked as before, and this one too for keys and the application folder.
FROZEN_HOME_PATH_FILES = {
    "cfdedbe534fd5de0706b80ec3648fb1ad08253002a3dc03ef56ad02caeeafe7e": "PROMPT_MANIFEST.json",
}


def redaction_problems(folder: Path, known_secrets=()) -> list:
    """Files whose text the repository's redaction check (run_study2.redact) would change, or that hold a known
    secret, a forbidden file name, or an absolute path outside the application folder."""
    from run_study2 import redact
    problems = []
    home = str(Path.home())
    app = str(APP_DIR.resolve())
    for f in sorted(Path(folder).rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(folder).as_posix()
        if f.name in (".env", "settings.ini") or f.suffix in (".ini", ".plist"):
            problems.append(f"{rel}: a settings or environment file must not be in the bundle")
            continue
        if f.suffix.lower() not in TEXT_SUFFIXES:
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        if redact(text, known_secrets) != text:
            problems.append(f"{rel}: contains a value that looks like an API key")
        elif home and home in text and FROZEN_HOME_PATH_FILES.get(sha256(f)) != f.name:
            problems.append(f"{rel}: contains a path in the user's home folder")
        elif app in text:
            problems.append(f"{rel}: contains an absolute path of the application folder")
    return problems


def known_secrets() -> list:
    """Keys in the environment (and the settings store, when the interface passes it); used only for comparison."""
    keys = [os.environ.get("ANTHROPIC_API_KEY", ""), os.environ.get("OPENROUTER_API_KEY", "")]
    return [k for k in keys if k and len(k) >= 8]


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------
def build_bundle(scope: str, out_dir, results_dir=None, runs_dir=None, prompts_dir=None, options: dict = None,
                 progress=None, secrets=(), now: datetime = None, keep_folder=None) -> Path:
    """Build the bundle zip in out_dir and return its path. Raises BundleError with a plain message."""
    from ui.data.guard import ArchiveWriteRefused, refuse_protected_output
    if scope not in SCOPES:
        raise BundleError(f"Unknown scope {scope}; use one of {', '.join(SCOPES)}.")
    options = {"print_quality": True, "include_prompts": True, "include_cost": True, **(options or {})}
    results_dir = Path(results_dir or APP_DIR / "results")
    runs_dir = Path(runs_dir or APP_DIR / "runs")
    prompts_dir = Path(prompts_dir or APP_DIR / "prompts")
    out_dir = Path(out_dir).expanduser()
    try:
        refuse_protected_output(out_dir)
    except ArchiveWriteRefused as e:
        raise BundleError(str(e)) from e
    say = progress or (lambda *a, **k: None)
    sources_ = collect_sources(scope, results_dir, runs_dir)
    work = Path(keep_folder) if keep_folder else Path(tempfile.mkdtemp(prefix="emometria_bundle_"))
    work.mkdir(parents=True, exist_ok=True)
    try:
        say("Copying the raw answers", 1, 8)
        write_results(sources_, work / "results")
        say("Building tables and charts", 2, 8)
        datas, _ = write_tables_and_figures(sources_, work, progress, options["print_quality"],
                                            cache_dir=work.parent / "emometria_cache")
        if options["include_prompts"]:
            say("Copying the prompts exactly as sent", 3, 8)
            write_prompts(work / "prompts", prompts_dir, any(s["kind"] in STUDY2_KINDS for s in sources_), sources_)
        say("Writing the run record", 4, 8)
        (work / "run_record.json").write_text(json.dumps(run_record(sources_, work / "results",
                                                                    options["include_cost"], prompts_dir),
                                                         indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        shutil.copyfile(APP_DIR / "DATA_NOTICE.md", work / "DATA_NOTICE.md")
        say("Writing the report (PDF and Word)", 5, 8)
        from ui import reports as RP
        from ui.pdf import html_to_pdf
        (work / "report").mkdir(exist_ok=True)
        doc = report_doc(datas, sources_)
        foot = _footer(datas, sources_)
        html_to_pdf(RP.to_html(doc), work / "report" / "report.pdf", title=f"{APP_NAME} report", footer=foot)
        RP.to_docx(doc, work / "report" / "report.docx", footer=foot)
        say("Writing README.pdf", 6, 8)
        html_to_pdf(RP.to_html(readme_doc(scope, sources_, options)), work / "README.pdf", title=f"{APP_NAME} README",
                    footer=foot)
        say("Checking every text file for keys and private paths", 7, 8)
        problems = redaction_problems(work, list(secrets) + known_secrets())
        if problems:
            raise BundleError("The bundle was not written, because the redaction check found: "
                              + "; ".join(problems[:10]) + ". Remove the value from the source file and try again.")
        files = sorted(p for p in work.rglob("*") if p.is_file())
        lines = [f"{sha256(p)}  {p.relative_to(work).as_posix()}" for p in files]
        (work / "checksums.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        out_dir.mkdir(parents=True, exist_ok=True)
        zpath = out_dir / bundle_name(scope, now)
        say("Packing the zip file", 8, 8)
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for p in sorted(p for p in work.rglob("*") if p.is_file()):
                zi = zipfile.ZipInfo(p.relative_to(work).as_posix(), ZIP_TIME)
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.external_attr = 0o644 << 16
                z.writestr(zi, p.read_bytes())
        return zpath
    finally:
        if not keep_folder:
            shutil.rmtree(work, ignore_errors=True)


# ---------------------------------------------------------------------------
# One part only (Export screen, "Or take just one part")
# ---------------------------------------------------------------------------
PARTS = {("tables", "xlsx"), ("tables", "csv"), ("charts", "png"), ("charts", "svg"), ("charts", "pdf"),
         ("raw", "json"), ("raw", "csv"), ("report", "pdf"), ("report", "docx")}


def build_part(scope: str, part: str, fmt: str, out_dir, results_dir=None, runs_dir=None, progress=None,
               now: datetime = None) -> Path:
    """Write one part of the bundle (a single file, or a zip when the part has several files)."""
    from ui.data.guard import ArchiveWriteRefused, refuse_protected_output
    if (part, fmt) not in PARTS:
        raise BundleError(f"Unknown part {part} in {fmt}.")
    out_dir = Path(out_dir).expanduser()
    try:
        refuse_protected_output(out_dir)
    except ArchiveWriteRefused as e:
        raise BundleError(str(e)) from e
    sources_ = collect_sources(scope, Path(results_dir or APP_DIR / "results"), Path(runs_dir or APP_DIR / "runs"))
    stamp = f"{(now or datetime.now()):%Y%m%d-%H%M}"
    out_dir.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="emometria_part_"))
    try:
        if part == "tables":
            write_tables_and_figures_tables_only(sources_, work, progress)
            if fmt == "xlsx":
                dest = out_dir / f"emometria_tables_{scope}_{stamp}.xlsx"
                shutil.copyfile(work / "tables" / "results.xlsx", dest)
                return dest
            return _zip_folder(work / "tables" / "csv", out_dir / f"emometria_tables_csv_{scope}_{stamp}.zip")
        if part == "charts":
            from ui.charts.export import build_all
            from ui.data.results import ResultsData
            for src in sources_:
                if src["kind"] in STUDY2_KINDS:
                    study2_outputs(src, work, (fmt,), 300, tables=False)
                else:
                    build_all(ResultsData(src), work, progress, formats=(fmt,),
                              prefix=source_prefixes(sources_)[src["key"]], write_workbook=False)
            return _zip_folder(work / "figures", out_dir / f"emometria_charts_{fmt}_{scope}_{stamp}.zip")
        if part == "raw":
            write_results(sources_, work / "results")
            if fmt == "json":
                if not any(f.name.endswith(".json") and ("_condition" in f.name or "_rep" in f.name)
                           for f in (work / "results").rglob("*.json")):
                    raise BundleError("There are no raw answers for this choice: the record files are not on this "
                                      "computer (for Study 2 and Study 2b, unzip the record package at the "
                                      "repository root first).")
                return _zip_folder(work / "results", out_dir / f"emometria_raw_answers_{scope}_{stamp}.zip")
            dest = out_dir / f"emometria_raw_answers_{scope}_{stamp}.csv"
            _raw_csv(work / "results", dest)
            return dest
        datas, _ = write_tables_and_figures_tables_only(sources_, work, progress)
        from ui import reports as RP
        doc = report_doc(datas, sources_)
        dest = out_dir / f"emometria_report_{scope}_{stamp}.{fmt}"
        if fmt == "pdf":
            from ui.pdf import html_to_pdf
            html_to_pdf(RP.to_html(doc), dest, title=f"{APP_NAME} report", footer=_footer(datas, sources_))
        else:
            RP.to_docx(doc, dest, footer=_footer(datas, sources_))
        return dest
    finally:
        shutil.rmtree(work, ignore_errors=True)


def write_tables_and_figures_tables_only(sources_, work, progress=None):
    from ui.charts.export import build_all
    from ui.data import tables as TB
    from ui.data.results import ResultsData
    datas, tables = [], []
    for src in sources_:
        if src["kind"] in STUDY2_KINDS:
            tables += study2_outputs(src, work, (), 96)
            continue
        d = ResultsData(src)
        datas.append(d)
        tables += build_all(d, work, progress, formats=(), prefix=source_prefixes(sources_)[src["key"]],
                            write_workbook=False)["tables"]
    TB.write_xlsx(tables, work / "tables" / "results.xlsx", about=_about(sources_, datas), index=True)
    return datas, tables


def study2_outputs(src, dest: Path, formats=("png", "svg", "pdf"), png_dpi: int = 300, tables: bool = True) -> list:
    """The Results view of Study 2 or Study 2b (C6): every table as CSV and every chart in the given formats, with
    the title, subtitle and source line of the screen (ui/charts/export.py). Returns the tables for the workbook."""
    from ui.charts import study2 as C2
    from ui.charts.export import save_chart, table_of
    from ui.data import tables as TB
    data = C2.Study2Source(src["root"], src.get("study"), src.get("app"))
    out = []
    for spec in C2.specs(data):
        if tables and spec.table is not None and not spec.id.endswith("_table"):   # a chart and its table card
            t = table_of(spec, data, None)
            out.append(t)
            (dest / "tables" / "csv").mkdir(parents=True, exist_ok=True)
            TB.write_csv(t, dest / "tables" / "csv" / f"{t.name}.csv")
        if spec.draw is not None:
            (dest / "figures").mkdir(parents=True, exist_ok=True)
            for fmt in formats:
                save_chart(spec, data, None, dest / "figures" / f"{spec.id}.{fmt}", fmt, png_dpi=png_dpi)
    return out


def _zip_folder(folder: Path, dest: Path) -> Path:
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(p for p in Path(folder).rglob("*") if p.is_file()):
            zi = zipfile.ZipInfo(p.relative_to(folder).as_posix(), ZIP_TIME)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, p.read_bytes())
    return dest


def _raw_csv(folder: Path, dest: Path):
    """Every item record of the Study 1 schema (<context>_condition<k>.json) and of the Study 2 schema
    (<context>_<condition>_rep<n>.json), one row each, with the study, run, arm, context, condition and replicate
    (Codex review of 1.1.0, section 3). Refused when there is no record: no header-only file."""
    import csv
    import re
    cols = ["file", "index", "question", "gold_emotion", "gold_sentiment", "predicted_emotion", "valid", "correct",
            "input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens",
            "study_id", "run_id", "arm", "context", "condition", "replicate"]
    s1, s2 = re.compile(r"(.+)_condition(\d+)\.json"), re.compile(r"(.+)_(s2[a-z]+)_rep(\d+)\.json")
    files = sorted(f for f in folder.rglob("*.json") if s1.fullmatch(f.name) or s2.fullmatch(f.name))
    if not files:
        raise BundleError("There are no raw answers for this choice: the record files are not on this computer "
                          "(for Study 2 and Study 2b, unzip the record package at the repository root first).")
    with open(dest, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(cols)
        for f in files:
            m1 = s1.fullmatch(f.name)
            for r in json.loads(f.read_text(encoding="utf-8")):
                u = r.get("usage") or {}
                run = r.get("run_id")
                arm = next((a for a in ("high", "low") if str(run or "").endswith(f"-{a}")), None) \
                    if str(r.get("study_id") or "").startswith("S2B") else None
                where = ([None, None, m1.group(1), m1.group(2), None] if m1 else
                         [r.get("study_id"), run, r.get("culture_key"), r.get("condition_code"), r.get("replicate")])
                w.writerow([f.relative_to(folder).as_posix(), r.get("index"), r.get("question"), r.get("gold_emotion"),
                            r.get("gold_sentiment"), r.get("predicted_emotion"), r.get("valid"), r.get("correct"),
                            u.get("input_tokens"), u.get("output_tokens"), u.get("cache_creation_input_tokens"),
                            u.get("cache_read_input_tokens"), *where[:2], arm, *where[2:]])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Emometria project bundle: one zip with everything about a study or run")
    ap.add_argument("--scope", required=True, choices=list(SCOPES))
    ap.add_argument("--out", required=True, help="folder for the zip file")
    ap.add_argument("--results-dir", default=None, help="folder of the Study 1 archive (default results/)")
    ap.add_argument("--runs-dir", default=None, help="folder of new runs (default runs/)")
    ap.add_argument("--prompts-dir", default=None, help="prompts folder (default prompts/)")
    ap.add_argument("--draft-charts", action="store_true", help="PNG at 96 dpi instead of 300 dpi")
    ap.add_argument("--no-prompts", action="store_true", help="leave the prompts out")
    ap.add_argument("--no-cost", action="store_true", help="leave cost and timing out of run_record.json")
    args = ap.parse_args(argv)
    print(f"{APP_NAME} {VERSION}: building the project bundle ({SCOPES[args.scope]})")
    try:
        path = build_bundle(args.scope, args.out, args.results_dir, args.runs_dir, args.prompts_dir,
                            {"print_quality": not args.draft_charts, "include_prompts": not args.no_prompts,
                             "include_cost": not args.no_cost},
                            progress=lambda text, done=0, total=0: print(f"  {text}" + (f" ({done} of {total})" if total else "")))
    except BundleError as e:
        print(str(e))
        return 2
    print(f"Wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
