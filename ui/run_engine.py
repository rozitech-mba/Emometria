"""
Run engine of the interface (specification Section 6.3).

The worker and signal mechanism of 1.0.0 is kept: LogBridge carries the log
lines and the progress, ApiWorker threads pull WorkItems from a shared queue
and call run_experiment.build_request and run_experiment.call_api, and the run
loop follows app.py _run_experiment of 1.0.0 (resume from the saved count,
rerun of invalid predictions, overwrite, maximum items per cell, the record
format and the cost summary).

Added in 1.1: pause and resume; the spending ceiling (the run pauses itself at
90 percent, computed from the usage each response returns and the model's
price); a checkpoint every CHECKPOINT_EVERY answers and at every pause; a call
that still fails after the runner's own retries pauses the run instead of
ending a worker silently, and is asked again on resume, so that a result file
always holds the answers in scenario order; plain-language events for the
activity panel; and the pace for the time-left estimate. API keys are never
written to the log.
"""

from __future__ import annotations

import queue
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QObject, QThread, QTimer, Signal

import config as cfg
from run_experiment import CONDITIONS, CULTURES, VALID_EMOTIONS, build_request, call_api, load_system_prompts, \
    model_subdir, read_json
from ui.data import messages as M
from ui.data.contexts import BY_KEY
from ui.data.money import CeilingMeter
from ui.data.progress import PaceEstimator, format_elapsed, format_time_left
from ui.data.runs import plan as plan_run, write_json


# ---------------------------------------------------------------------------
# Signal bridge: worker thread -> GUI (1.0.0, with the activity event added)
# ---------------------------------------------------------------------------
class LogBridge(QObject):
    message = Signal(str)
    progress = Signal(int, int)  # current, total
    finished = Signal()
    error = Signal(str)
    event = Signal(str, str)     # state word, plain sentence


class WorkItem:
    """Represents a single API call to be made (1.0.0)."""

    def __init__(self, index, condition, culture_key, country, question, gold_emotion, system_prompts, extra=None):
        self.index = index
        self.condition = condition
        self.culture_key = culture_key
        self.country = country
        self.question = question
        self.gold_emotion = gold_emotion
        self.system_prompts = system_prompts
        self.extra = extra or {}


class WorkResult:
    """Result from a completed API call (1.0.0)."""

    def __init__(self, work_item, predicted, usage):
        self.work_item = work_item
        self.predicted = predicted
        self.usage = usage


DRY_USAGE = {"input_tokens": 0, "output_tokens": 0, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0}


class ApiWorker(QThread):
    """QThread that pulls from a shared queue (1.0.0), now pausable and reporting failed calls."""

    result_ready = Signal(object)   # WorkResult
    call_failed = Signal(object, object)  # WorkItem, exception

    def __init__(self, work_queue, client, dry_run, stop_flag, provider="anthropic", model=cfg.DEFAULT_MODEL,
                 paused=lambda: False, call_fn=None, on_thread=None, parent=None):
        super().__init__(parent)
        self._queue = work_queue
        self._client = client
        self._dry_run = dry_run
        self._stop_flag = stop_flag
        self._provider = provider
        self._model = model
        self._paused = paused
        self._call = call_fn or call_api
        self._on_thread = on_thread

    def run(self):
        if self._on_thread:
            self._on_thread(threading.get_ident())
        while not self._stop_flag():
            if self._paused():
                time.sleep(0.05)
                continue
            try:
                item = self._queue.get(timeout=0.1)
            except queue.Empty:
                continue
            if item is None:  # poison pill
                break
            req = build_request(condition=item.condition, culture_key=item.culture_key, question=item.question,
                                country=item.country, system_prompts=item.system_prompts)
            if self._dry_run:
                predicted, usage = "DRYRUN", dict(DRY_USAGE)
            else:
                try:
                    predicted, usage = self._call(self._client, req["system"], req["messages"],
                                                  provider=self._provider, model=self._model)
                except Exception as e:  # noqa: BLE001 (reported to the controller, never lost)
                    self.call_failed.emit(item, e)
                    continue
            self.result_ready.emit(WorkResult(item, predicted, usage))


class _StderrTap:
    """Routes the runner's retry lines (printed to stderr by run_experiment.call_api) to the activity panel."""

    def __init__(self, original, threads: set, sink):
        self.original, self.threads, self.sink = original, threads, sink

    def write(self, s):
        if threading.get_ident() in self.threads and s.strip():
            parsed = M.parse_runner_line(s)
            if parsed:
                self.sink(*parsed)
        return self.original.write(s)

    def flush(self):
        return self.original.flush()

    def __getattr__(self, name):
        return getattr(self.original, name)


def _normalise(predicted: str) -> str:
    """1.0.0 normalisation: strip punctuation, first word."""
    return predicted.strip(".,!?;:'\"").split()[0] if predicted.split() else predicted


class RunController(QObject):
    """Owns one run at a time and exposes its state to the Run screen, the rail and the window title."""

    updated = Signal()
    _keyed = Signal(str, str, str)   # posted from the run threads, handled on the interface thread
    _ended = Signal()

    def __init__(self, app_state=None, parent=None):
        super().__init__(parent)
        self.app_state = app_state
        self.bridge = LogBridge()
        self.log_lines = []
        self.events = []            # [{"time", "word", "text", "key"}], newest first
        self.bridge.message.connect(self._append_log)
        self.bridge.event.connect(self._add_event)
        self._lock = threading.Lock()
        self._reset()
        self._card_dismissed = True
        self._timer = QTimer(self)
        self._timer.setInterval(500)
        self._timer.timeout.connect(self.updated.emit)
        self._thread = None
        self._worker_threads = set()
        self._keyed.connect(self._add_event)
        self._ended.connect(self._on_ended)

    def _on_ended(self):
        self._timer.stop()
        self.updated.emit()

    def _reset(self):
        self.state = "idle"         # idle | running | paused | finished | stopped | error
        self.config = {}
        self.planned = self.already = self.remaining = 0
        self.done = self.invalid = self.retries = self.failed_calls = 0
        self.cells = []
        self.cell_index = 0
        self.current = None
        self.failed_cells = set()
        self.pause_reason = ""
        self.pause_text = ""
        self.end_text = ""
        self.meter = None
        self.pace = PaceEstimator()
        self.started_at = None
        self.ended_at = None
        self._stop = False
        self._paused = False
        self._retry = []
        self._pause_started = None
        self._paused_total = 0.0

    # ----- public API -----
    def start(self, config: dict):
        """config: provider, api_key, model, data_dir, prompts_dir, output_dir, culture, condition, max_items,
        dry_run, overwrite, rerun_invalid, parallel_requests, ceiling, prices; optional call_fn, client_factory."""
        if self.state in ("running", "paused"):
            raise RuntimeError("A run is already active.")
        self.events.clear()
        self.log_lines.clear()
        self._reset()
        self.config = dict(config)
        self.meter = CeilingMeter(config.get("ceiling"), config.get("prices"), bool(config.get("dry_run")))
        cultures = [config["culture"]] if config.get("culture") else list(CULTURES.keys())
        conditions = [config["condition"]] if config.get("condition") else list(CONDITIONS)
        p = plan_run(config["output_dir"] and Path(config["output_dir"]), config["model"], config["data_dir"],
                     cultures, conditions, config.get("max_items"), config.get("overwrite"),
                     config.get("rerun_invalid"))
        self.planned, self.already, self.remaining = p["planned"], p["already"], p["remaining"]
        self.cells = p["cells"]
        self.state = "running"
        self._card_dismissed = False
        self.started_at = time.monotonic()
        self._timer.start()
        self._thread = threading.Thread(target=self._run_worker, daemon=True)
        self._thread.start()
        self.updated.emit()

    def pause(self, reason: str = "user", text: str = ""):
        if self.state != "running":
            return
        with self._lock:
            self._paused = True
            self.state = "paused"
            self.pause_reason = reason
            self.pause_text = text
            self._pause_started = time.monotonic()
        if reason == "user":
            self.bridge.event.emit("PAUSED", "Paused by you. Every answer so far is saved. Press Resume to "
                                             "continue from the next scenario.")
        self.updated.emit()

    def resume(self, ceiling=None, prices=None) -> bool:
        if self.state != "paused":
            return False
        if ceiling is not None:
            self.meter.ceiling = ceiling
        if prices is not None:
            self.meter.prices = prices
        if self.meter.must_pause():
            self.bridge.event.emit("PAUSED", M.ceiling_still_reached(self.meter.spent, self.meter.ceiling))
            self.updated.emit()
            return False
        with self._lock:
            if self._pause_started:
                self._paused_total += time.monotonic() - self._pause_started
            self._pause_started = None
            self._paused = False
            self.state = "running"
            self.pause_reason = ""
            self.pause_text = ""
        self.pace.reset()
        self.bridge.event.emit("RESUMED", "Resumed. The run continues from the next scenario.")
        self.updated.emit()
        return True

    def stop(self):
        if self.state not in ("running", "paused"):
            return
        self._stop = True
        self._paused = False
        self.bridge.message.emit("\n--- STOP REQUESTED (waiting for in-flight requests) ---\n")

    def shutdown(self, timeout=10.0):
        self.stop()
        if self._thread is not None:
            self._thread.join(timeout)

    def wait(self, timeout=60.0) -> bool:
        if self._thread is None:
            return True
        self._thread.join(timeout)
        return not self._thread.is_alive()

    def dismiss_card(self):
        self._card_dismissed = True
        self.updated.emit()

    def card_visible(self) -> bool:
        return not self._card_dismissed and self.state != "idle"

    # ----- state for the screens -----
    def elapsed(self) -> float:
        if self.started_at is None:
            return 0.0
        end = self.ended_at or time.monotonic()
        paused = self._paused_total + ((time.monotonic() - self._pause_started) if self._pause_started else 0.0)
        return max(0.0, end - self.started_at - paused)

    def status(self) -> dict:
        total_done = self.already + self.done
        pct = int(100 * total_done / self.planned) if self.planned else 0
        if self.state in ("finished",) and self.planned:
            pct = int(100 * total_done / self.planned)
        left = self.pace.seconds_left(self.remaining - self.done) if self.state == "running" else None
        need = ""
        if self.state == "paused":
            need = {"ceiling": "raise the ceiling in Setup, then Resume in Run",
                    "failed": "check the connection, then Resume in Run"}.get(self.pause_reason,
                                                                             "resume or stop the paused run in Run")
        return {
            "state": self.state, "pct": pct, "planned": self.planned, "done_total": total_done, "done": self.done,
            "remaining": max(0, self.remaining - self.done), "spent": self.meter.spent if self.meter else 0.0,
            "ceiling": self.meter.ceiling if self.meter else None, "pause_at": self.meter.pause_at if self.meter else None,
            "priced": bool(self.meter and self.meter.prices), "dry_run": bool(self.config.get("dry_run")),
            "time_left": format_time_left(left) if self.state == "running" else "",
            "elapsed": format_elapsed(self.elapsed()), "cell_index": self.cell_index, "cells": len(self.cells),
            "current": self.current, "failed_cells": set(self.failed_cells), "pause_reason": self.pause_reason,
            "pause_text": self.pause_text, "pause_need": need, "invalid": self.invalid, "retries": self.retries,
            "failed_calls": self.failed_calls, "model": self.config.get("model"),
            "provider": self.config.get("provider"), "end_text": self.end_text,
        }

    def card_info(self):
        """What the rail's run card shows, or None when it is hidden."""
        if not self.card_visible():
            return None
        s = self.status()
        money = M.money(s["spent"])
        if s["dry_run"]:
            spend = "Practice run, no model was called"
        elif s["ceiling"] is not None:
            spend = f"{money} of {M.money(s['ceiling'])}"
        elif s["priced"]:
            spend = f"{money} spent"
        else:
            spend = "Cost not available"
        lines = [f"{s['done_total']:,} of {s['planned']:,} calls", spend]
        if self.state == "running":
            title = "Run in progress"
            lines.append(s["time_left"])
        elif self.state == "paused":
            title = {"ceiling": "Paused at the ceiling", "failed": "Paused after a failed call"}.get(
                self.pause_reason, "Paused by you")
            need = s["pause_need"]
            lines.append(need[:1].upper() + need[1:])
        elif self.state == "finished":
            title = "Run finished"
            lines.append("Next: open the results")
        elif self.state == "stopped":
            title = "Stopped by you"
            lines.append("Run again to continue")
        else:
            title = "Run ended with a problem"
            lines.append("See the Run screen")
        return {"title": title, "pct": f"{s['pct']}%", "fraction": s["pct"] / 100, "lines": lines,
                "ended": self.state in ("finished", "stopped", "error")}

    # ----- log and events -----
    def _append_log(self, text):
        self.log_lines.append(text)
        if len(self.log_lines) > 20000:
            del self.log_lines[:5000]

    def _add_event(self, word, text, key=""):
        ev = {"time": datetime.now().strftime("%H:%M:%S"), "word": word, "text": text, "key": key}
        if key and self.events and self.events[0].get("key") == key:
            self.events[0] = ev
        elif key and self.state != "running":
            # E5: a progress line that arrives after a pause (answers in flight) updates the line of its cell in
            # place, below the PAUSED line, so that after a pause the newest line is the pause
            same = next((i for i, e in enumerate(self.events) if e.get("key") == key), None)
            if same is not None:
                ev["time"] = self.events[same]["time"]
                self.events[same] = ev
            else:
                self.events.insert(1 if self.events else 0, ev)
        else:
            self.events.insert(0, ev)
            del self.events[60:]
        if word in ("WAITED", "RETRIED"):
            self.retries += 1
        self.updated.emit()

    def _queue_keyed(self, word, text, key):
        """A keyed event replaces the previous line of the same cell (the RUNNING line)."""
        self._keyed.emit(word, text, key)

    # ----- the run (thread) -----
    def _run_worker(self):
        original = sys.stderr
        sys.stderr = _StderrTap(original, self._worker_threads, lambda w, t: self.bridge.event.emit(w, t))
        try:
            self._run_experiment(self.config)
            if self._stop:
                self.state = "stopped"
                self.end_text = M.stopped(self.already + self.done)
                self.bridge.event.emit("STOPPED", self.end_text)
            else:
                self.state = "finished"
                self.end_text = M.finished(self.done, self.meter.spent if self.meter.prices else None,
                                           bool(self.config.get("dry_run")))
                self.bridge.event.emit("DONE", self.end_text)
        except Exception as e:  # noqa: BLE001
            from study2_guard import ArchiveWriteRefused
            self.state = "error"
            if isinstance(e, ArchiveWriteRefused):
                from ui.data.paths import scrub
                self.end_text = f"{scrub(str(e))} Nothing was sent and nothing was written."
            else:
                self.end_text = (f"The run stopped: {M.describe_exception(e)}. Every answer received before it is "
                                 "saved. The technical log has the details.")
                self.bridge.message.emit(f"ERROR: {type(e).__name__}: {e}")
            self.bridge.event.emit("FAILED", self.end_text)
            self.bridge.error.emit(self.end_text)
        finally:
            sys.stderr = original
            self.ended_at = time.monotonic()
            self.bridge.finished.emit()
            self._ended.emit()

    def _client(self, config):
        if config.get("dry_run"):
            return None
        if "client_factory" in config:
            return config["client_factory"]()
        if config["provider"] == "openrouter":
            import requests
            session = requests.Session()
            session.headers.update({
                "Authorization": f"Bearer {config['api_key']}",
                "HTTP-Referer": "https://github.com/rozitech-mba/emometria",
                "X-Title": "Emometria",
                "Content-Type": "application/json",
            })
            return session
        import anthropic
        return anthropic.Anthropic(api_key=config["api_key"])

    def _wait_if_paused(self):
        while self._paused and not self._stop:
            time.sleep(0.05)

    def _process_batch(self, work_items, client, config, on_result, start_index=None, save=None):
        """Process WorkItems with ApiWorker threads; returns {index: WorkResult}."""
        if not work_items:
            return {}
        work_queue = queue.Queue()
        results = {}
        pending = {wi.index for wi in work_items}
        lock = threading.Lock()
        n_workers = min(int(config.get("parallel_requests") or 1), len(work_items))

        def got(wr):
            wi = wr.work_item
            wr.predicted = _normalise(wr.predicted)
            wr.valid = wr.predicted in VALID_EMOTIONS
            wr.correct = wr.valid and wr.predicted == wi.gold_emotion
            with lock:
                results[wi.index] = wr
                pending.discard(wi.index)
            on_result(wr, len(results), len(work_items))
            if save and len(results) % cfg.CHECKPOINT_EVERY == 0:
                save(results, final=False)

        def failed(wi, exc):
            with lock:
                self._retry.append(wi)
                self.failed_calls += 1
                self.failed_cells.add((wi.culture_key, wi.condition))
            self.bridge.message.emit(f"    CALL FAILED after retries: {type(exc).__name__}: {exc}")
            if self.state == "running":
                text = M.call_failed(M.describe_exception(exc))
                self.pause("failed", text)
                self.bridge.event.emit("FAILED", text)

        for item in work_items:
            work_queue.put(item)
        workers = []
        for _ in range(n_workers):
            w = ApiWorker(work_queue, client, config.get("dry_run"), lambda: self._stop, provider=config["provider"],
                          model=config["model"], paused=lambda: self._paused, call_fn=config.get("call_fn"),
                          on_thread=self._worker_threads.add)
            w.result_ready.connect(got, type=_direct())
            w.call_failed.connect(failed, type=_direct())
            workers.append(w)
            w.start()
        last_save = time.monotonic()
        while pending and not self._stop:
            if self._paused:
                if save and time.monotonic() - last_save > 0.5:
                    save(results, final=False)
                    last_save = time.monotonic()
                time.sleep(0.05)
                continue
            with lock:
                retry, self._retry = self._retry, []
            for wi in retry:
                work_queue.put(wi)
                self.failed_cells.discard((wi.culture_key, wi.condition))
            time.sleep(0.05)
        for _ in workers:
            work_queue.put(None)
        for w in workers:
            w.wait(5000)
        return results

    def _on_result(self, wr, count, expected):
        wi = wr.work_item
        self.done += 1
        if not wr.valid:
            self.invalid += 1
        self.pace.tick()
        if "old_pred" in wi.extra:
            mark = "+" if wr.correct else ("~" if wr.valid else "!")
            self.bridge.message.emit(f"    [{count}/{expected}] {mark} was={wi.extra['old_pred']} now={wr.predicted} "
                                     f"gold={wi.gold_emotion}")
        else:
            mark = "+" if wr.correct else "-"
            self.bridge.message.emit(f"    [{count}/{expected}] {mark} predicted={wr.predicted} gold={wi.gold_emotion} "
                                     f"q={wi.question[:60]}")
        self.bridge.progress.emit(self.done, max(self.remaining, 1))
        if not self.config.get("dry_run") and self.meter.add(wr.usage) and self.state == "running":
            text = M.ceiling_pause(self.meter.spent, self.meter.ceiling)
            self.pause("ceiling", text)
            self.bridge.event.emit("PAUSED", text)

    def _run_experiment(self, config):
        """1.0.0 app.py _run_experiment, with the 1.1 additions described in the module docstring."""
        log = self.bridge.message.emit
        from ui.data.guard import refuse_protected_output
        refuse_protected_output(config["output_dir"])
        data_dir = Path(config["data_dir"])
        output_dir = Path(config["output_dir"]) / model_subdir(config["model"])
        refuse_protected_output(output_dir)   # the model folder itself, which may be a link (Codex review of 1.1.0)
        prompts_dir = Path(config["prompts_dir"])
        output_dir.mkdir(parents=True, exist_ok=True)
        rel_root = Path(config["output_dir"]).name
        log(f"Provider: {config['provider']}, Model: {config['model']}")
        log(f"API key: {'set' if config.get('api_key') else '(empty)'}")
        log(f"Results folder: {output_dir}")
        log(f"Parallel requests: {config.get('parallel_requests', 1)}")
        log("Loading system prompts...")
        system_prompts = load_system_prompts(prompts_dir)
        log(f"  Loaded {len(system_prompts)} prompt files.")
        client = self._client(config)
        mode = "practice run (dry run, nothing is sent)" if config.get("dry_run") else "live run"
        self.bridge.event.emit("STARTED", f"Started a {mode} with {config['model']}: {self.remaining:,} scenarios to "
                                          f"answer, {self.already:,} already saved.")
        culture_keys = [config["culture"]] if config.get("culture") else list(CULTURES.keys())
        conditions = [config["condition"]] if config.get("condition") else CONDITIONS
        tokens = {"in": 0, "out": 0, "cw": 0, "cr": 0, "calls": 0}
        self.tokens = tokens

        def count_usage(results):
            if config.get("dry_run"):
                return
            for wr in results:
                tokens["calls"] += 1
                tokens["in"] += wr.usage.get("input_tokens", 0) or 0
                tokens["out"] += wr.usage.get("output_tokens", 0) or 0
                tokens["cw"] += wr.usage.get("cache_creation_input_tokens", 0) or 0
                tokens["cr"] += wr.usage.get("cache_read_input_tokens", 0) or 0

        for culture_key in culture_keys:
            if self._stop:
                break
            culture_info = CULTURES[culture_key]
            country = BY_KEY[culture_key]["country"]
            data_file = data_dir / culture_info["file"]
            if not data_file.exists():
                log(f"SKIPPING {culture_key}: {data_file} not found")
                from ui.data.paths import show
                self.bridge.event.emit("SKIPPED", M.no_data_file(country, show(data_file)))
                continue
            data = read_json(data_file)
            log(f"\n{'=' * 60}")
            log(f"Culture: {culture_key} ({culture_info['country']}) -- {len(data)} items")
            log(f"{'=' * 60}")
            for condition in conditions:
                if self._stop:
                    break
                self._wait_if_paused()
                self.cell_index = self.cells.index((culture_key, condition)) + 1 if (culture_key, condition) in self.cells else 0
                self.current = (culture_key, condition)
                result_file = output_dir / f"{culture_key}_condition{condition}.json"
                rel = f"{rel_root}/{output_dir.name}/{result_file.name}"
                key = f"{culture_key}|{condition}"

                if config.get("rerun_invalid"):
                    if not result_file.exists():
                        log(f"  Condition {condition}: no results file, skipping.")
                        continue
                    results = read_json(result_file)
                    invalid_indices = [j for j, r in enumerate(results) if not r["valid"]]
                    if not invalid_indices:
                        log(f"  Condition {condition}: no invalid predictions, skipping.")
                        continue
                    log(f"  Condition {condition}: rerunning {len(invalid_indices)} invalid predictions")
                    items = [WorkItem(index=j, condition=condition, culture_key=culture_key,
                                      country=culture_info["country"], question=results[j]["question"],
                                      gold_emotion=results[j]["gold_emotion"], system_prompts=system_prompts,
                                      extra={"old_pred": results[j]["predicted_emotion"]}) for j in invalid_indices]
                    self._log_first_prompt(items[0])

                    def patch(done, final=True):
                        for wr in list(done.values()):
                            j = wr.work_item.index
                            results[j].update(predicted_emotion=wr.predicted, valid=wr.valid, correct=wr.correct,
                                              usage=wr.usage)
                        write_json(result_file, results)

                    done = self._process_batch(items, client, config, self._cell_progress(country, condition, key),
                                               save=patch)
                    patch(done)
                    count_usage(done.values())
                    valid_count = sum(1 for r in results if r["valid"])
                    log(f"    DONE: {valid_count}/{len(results)} now valid")
                    self.bridge.event.emit("SAVED", f"{country}, C{condition}: invalid replies asked again; "
                                                    f"{valid_count:,} of {len(results):,} now valid. Saved to {rel}")
                    continue

                existing = []
                start_idx = 0
                if result_file.exists() and not config.get("overwrite"):
                    existing = read_json(result_file)
                    start_idx = len(existing)
                    if start_idx >= len(data):
                        log(f"  Condition {condition}: already complete ({start_idx}/{len(data)}), skipping.")
                        self.bridge.event.emit("SKIPPED", M.cell_skipped_complete(country, condition, len(data)))
                        continue
                    log(f"  Condition {condition}: resuming from item {start_idx}/{len(data)}")
                else:
                    log(f"  Condition {condition}: starting fresh")
                end_idx = len(data)
                if config.get("max_items") is not None:
                    end_idx = min(end_idx, start_idx + config["max_items"])
                items = []
                for i in range(start_idx, end_idx):
                    item = data[i]
                    items.append(WorkItem(index=i, condition=condition, culture_key=culture_key,
                                          country=culture_info["country"], question=item["text_eng"],
                                          gold_emotion=item["emotion_eng"].strip().lower(),
                                          system_prompts=system_prompts,
                                          extra={"gold_sentiment": item["sentiment_eng"].strip().lower()}))
                if not items:
                    continue
                self._log_first_prompt(items[0])
                base = list(existing)

                def records(done):
                    """The contiguous answers after the saved ones (scenario order is never broken)."""
                    out, i = [], start_idx
                    while i in done:
                        wr = done[i]
                        wi = wr.work_item
                        out.append({"index": wi.index, "question": wi.question, "gold_emotion": wi.gold_emotion,
                                    "gold_sentiment": wi.extra.get("gold_sentiment", ""),
                                    "predicted_emotion": wr.predicted, "valid": wr.valid, "correct": wr.correct,
                                    "usage": wr.usage})
                        i += 1
                    return out

                def save(done, final=True):
                    write_json(result_file, base + records(dict(done)))

                done = self._process_batch(items, client, config, self._cell_progress(country, condition, key),
                                           save=save)
                kept = records(done)
                write_json(result_file, base + kept)
                count_usage([done[r["index"]] for r in kept])
                lost = len(done) - len(kept)
                if lost:
                    self.bridge.event.emit("SAVED", M.unsaved_after_failure(lost))
                results = base + kept
                total = len(results)
                if total > 0:
                    correct_count = sum(1 for r in results if r["correct"])
                    valid_count = sum(1 for r in results if r["valid"])
                    log(f"    DONE: {correct_count}/{total} correct ({correct_count / total:.1%}), "
                        f"{valid_count}/{total} valid predictions")
                if total >= len(data):
                    self.bridge.event.emit("SAVED", M.cell_saved(country, condition, total, len(data), rel))
                else:
                    self.bridge.event.emit("SAVED", M.cell_partial_saved(country, condition, total, len(data), rel))

        self.current = None
        if not config.get("dry_run") and tokens["calls"] > 0:
            log(f"\n{'=' * 60}")
            log("COST SUMMARY")
            log(f"{'=' * 60}")
            log(f"  Provider:               {config['provider']}")
            log(f"  Model:                  {config['model']}")
            log(f"  Total API calls:        {tokens['calls']:,}")
            log(f"  Input tokens:           {tokens['in']:,}")
            log(f"  Output tokens:          {tokens['out']:,}")
            log(f"  Cache write tokens:     {tokens['cw']:,}")
            log(f"  Cache read tokens:      {tokens['cr']:,}")
            if self.meter.prices:
                log(f"  TOTAL COST (from returned usage and {self.meter.prices.get('source', 'the price table')}): "
                    f"{M.money(self.meter.spent)}"
                    + (f" of {M.money(self.meter.ceiling)}" if self.meter.ceiling is not None else ""))
            else:
                log("  Cost not available for this model (no known price).")
        log("\n--- Stopped by user ---" if self._stop else "\n--- Experiment complete ---")

    def _cell_progress(self, country, condition, key):
        invalid = [0]

        def on_result(wr, count, expected):
            self._on_result(wr, count, expected)
            if not wr.valid:
                invalid[0] += 1
            # H4: updated on every answer, so the line counts what the tiles count, also after a pause
            self._queue_keyed("RUNNING", M.cell_progress(country, condition, count, expected, invalid[0],
                                                         bool(self.config.get("dry_run"))), key)
        return on_result

    def _log_first_prompt(self, first):
        req = build_request(condition=first.condition, culture_key=first.culture_key, question=first.question,
                            country=first.country, system_prompts=first.system_prompts)
        sys_text = req["system"]
        self.bridge.message.emit("    --- SYSTEM PROMPT ---")
        self.bridge.message.emit(f"    {sys_text[:300] + '...' if sys_text and len(sys_text) > 300 else sys_text}")
        self.bridge.message.emit("    --- USER MESSAGE ---")
        self.bridge.message.emit(f"    {req['messages'][0]['content'][:300]}")
        self.bridge.message.emit("    ---------------------")


def _direct():
    from PySide6.QtCore import Qt
    return Qt.ConnectionType.DirectConnection
