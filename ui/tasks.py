"""Background tasks with a visible step (specification Section 4.3 item 3 and Section 11).

Long work runs in a Python thread; its step, result or failure arrive on the
interface thread through Qt signals, so no screen appears frozen.
"""

from __future__ import annotations

import threading
import traceback

from PySide6.QtCore import QObject, Signal


class Task(QObject):
    step = Signal(str, int, int)     # text, done, total (total 0: length unknown)
    done = Signal(object)
    failed = Signal(str, str)        # plain message, technical detail

    def __init__(self, fn, *args, parent=None, **kwargs):
        super().__init__(parent)
        self.fn, self.args, self.kwargs = fn, args, kwargs
        self.thread = None
        self.result = None

    def progress(self, text: str, done: int = 0, total: int = 0):
        self.step.emit(text, int(done or 0), int(total or 0))

    def start(self):
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        return self

    def _run(self):
        try:
            self.result = self.fn(*self.args, progress=self.progress, **self.kwargs)
        except Exception as e:  # noqa: BLE001
            from ui.data.messages import describe_exception
            self.failed.emit(f"The task stopped: {describe_exception(e)}. Nothing was changed.",
                             traceback.format_exc())
            return
        self.done.emit(self.result)

    def wait(self, timeout: float = None):
        if self.thread is not None:
            self.thread.join(timeout)


_live = set()


def run_task(fn, *args, on_step=None, on_done=None, on_failed=None, **kwargs) -> Task:
    """Start fn(*args, progress=..., **kwargs) in the background and connect the callbacks."""
    t = Task(fn, *args, **kwargs)
    _live.add(t)
    if on_step:
        t.step.connect(on_step)
    if on_done:
        t.done.connect(on_done)
    if on_failed:
        t.failed.connect(on_failed)
    t.done.connect(lambda _=None: _live.discard(t))
    t.failed.connect(lambda *_: _live.discard(t))
    return t.start()
