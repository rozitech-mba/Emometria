"""Export screen, step 6 (specification Section 6.6; Export mock-up)."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QUrl, Qt
from PySide6.QtGui import QDesktopServices, QGuiApplication
from PySide6.QtWidgets import QCheckBox, QComboBox, QFileDialog, QFrame, QMessageBox, QProgressDialog

import export_bundle as EB
from ui.data.paths import show as show_path
from ui import settings as S, tokens as T
from ui.data import about as A
from ui.pages.base import Page
from ui.tasks import run_task
from ui.widgets.base import Band, Card, PageHeader, TaskProgress, button, hbox, label, serif, vbox

TREE = (("README.pdf", "What is inside and how to cite it"),
        ("results/", "Raw model answers, one file per cell"),
        ("tables/results.xlsx", "Every table, one sheet each"),
        ("tables/csv/", "The same tables as CSV"),
        ("figures/", "Every chart as PNG, SVG and PDF"),
        ("report/", "Statistical report with intervals and tests"),
        ("prompts/", "The prompts exactly as sent"),
        ("run_record.json", "Model, settings, dates and cost"),
        ("checksums.txt", "SHA-256 of every file"))

PARTS = (("tables", "Tables", "One Excel workbook with a sheet for every table, ready for your own analysis.",
          (("xlsx", "Excel"), ("csv", "CSV"))),
         ("charts", "Charts", "Every chart, sized for a paper or a slide.", (("png", "PNG"), ("svg", "SVG"), ("pdf", "PDF"))),
         ("raw", "Raw answers", "Each model answer next to its scenario and the expected label.",
          (("json", "JSON"), ("csv", "CSV"))),
         ("report", "Report", "Findings, intervals and tests in one document.", (("pdf", "PDF"), ("docx", "Word"))))


class ExportPage(Page):
    key = "export"

    def __init__(self, app_state, parent=None):
        super().__init__(app_state, parent)
        # Hooks the tests replace (no dialogs offscreen).
        self.ask_folder = lambda: QFileDialog.getExistingDirectory(self, "Where should the file go?", str(Path.home()))
        self.notify = self._notify
        self.lay.addWidget(PageHeader("STEP 6 OF 6", "Export", "Take everything with you: results, charts, tables and "
                                                                "the full record of the run."))
        self.lay.addWidget(self._band())
        self.lay.addWidget(serif("Or take just one part", 21))
        parts = hbox(spacing=14)
        for key, title, text, formats in PARTS:
            c = Card(padding=(18, 16, 18, 18), spacing=10)
            c.setObjectName(f"export_part_{key}")
            c.lay.addWidget(serif(title, 19))
            c.lay.addWidget(label(text, 13.5, colour=T.MUTED, wrap=True), 1)
            row = hbox(spacing=8)
            for fmt, flabel in formats:
                b = button(flabel, "outline", icon="download", name=f"export_{key}_{fmt}",
                           tip=f"Download {title.lower()} as {flabel}")
                b.clicked.connect(lambda _=False, k=key, f=fmt: self.download_part(k, f))
                row.addWidget(b)
            row.addStretch(1)
            c.lay.addLayout(row)
            parts.addWidget(c, 1)
        self.lay.addLayout(parts)
        bottom = hbox(spacing=18)
        opts = Card(padding=(20, 16, 20, 16), spacing=4)
        opts.lay.addWidget(serif("Options", 19))
        self.opt_quality = QCheckBox("Charts at print quality, 300 dpi")
        self.opt_prompts = QCheckBox("Include the prompts exactly as sent")
        self.opt_cost = QCheckBox("Include cost and timing of every call")
        for cb, name in ((self.opt_quality, "export_opt_quality"), (self.opt_prompts, "export_opt_prompts"),
                         (self.opt_cost, "export_opt_cost")):
            cb.setChecked(True)
            cb.setObjectName(name)
            opts.lay.addWidget(cb)
        opts.lay.addStretch(1)
        bottom.addWidget(opts, 3)
        cite = Card(padding=(20, 16, 20, 18), spacing=10)
        head = hbox(spacing=10)
        head.addWidget(serif("How to cite", 19), 1)
        copy = button("Copy citation", "quiet", icon="copy", name="export_copy_citation")
        copy.clicked.connect(self.copy_citation)
        head.addWidget(copy)
        cite.lay.addLayout(head)
        box = QFrame()
        box.setObjectName("quote")
        box.setAttribute(Qt.WA_StyledBackground, True)
        bl = vbox(box, 0, (14, 12, 14, 12))
        bl.addWidget(label(A.citation(), 14, wrap=True, selectable=True, name="export_citation"))
        cite.lay.addWidget(box)
        self.copied = label("Every download carries a list of checksums, so a reader can confirm that no file was "
                            "changed. Scenario texts come from the CuLEmo dataset and keep their original terms.", 12.5,
                            colour=T.MUTED, wrap=True)
        cite.lay.addWidget(self.copied)
        bottom.addWidget(cite, 4)
        self.lay.addLayout(bottom)
        self.lay.addStretch(1)
        self.refresh()

    def _band(self):
        band = Band(padding=(30, 28, 30, 28), spacing=28)
        row = hbox(spacing=28)
        band.lay.addLayout(row)
        left = vbox(spacing=14)
        left.addWidget(label("ONE FILE, EVERYTHING INSIDE", T.SIZE_CAPS, 600, T.ACCENT_ON_DARK, letter_spacing=1.2))
        left.addWidget(serif("Download the whole project", 30, T.WHITE))
        left.addWidget(label("Raw answers, tables in Excel, every chart, the statistical report and the exact settings. "
                             "Enough for someone else to read it, check it and build on it.", 14.5,
                             colour=T.ON_INK_TEXT, wrap=True))
        left.addWidget(label("What to include", T.SIZE_SMALL, 600, T.ON_INK_MUTED))
        self.scope = QComboBox()
        self.scope.setProperty("onInk", True)
        self.scope.setObjectName("export_scope")
        self.scope.setAccessibleName("What to include")
        self.scope.currentIndexChanged.connect(self._update_name)
        left.addWidget(self.scope)
        r = hbox(spacing=14)
        self.go = button("Download project", "accent", icon="download", name="export_download_project")
        self.go.setMinimumHeight(52)
        self.go.clicked.connect(lambda: self.download_project())
        r.addWidget(self.go)
        self.filename = label("", 12.5, colour=T.ON_INK_MUTED, kind="mono", name="export_filename")
        r.addWidget(self.filename, 1)
        left.addLayout(r)
        self.task = TaskProgress(on_ink=True)
        self.task.setObjectName("export_task")
        left.addWidget(self.task)
        row.addLayout(left, 10)
        inside = QFrame()
        inside.setObjectName("bandRaised")
        inside.setAttribute(Qt.WA_StyledBackground, True)
        il = vbox(inside, 9, (16, 16, 18, 16))
        il.addWidget(label("INSIDE THE FILE", T.SIZE_CAPS, 600, T.ON_INK_SUBTLE, letter_spacing=1.2))
        for path, what in TREE:
            rr = hbox(spacing=14)
            p = label(path, 13, colour=T.ACCENT_ON_DARK, kind="mono")
            p.setFixedWidth(176)
            rr.addWidget(p)
            rr.addWidget(label(what, 13, colour=T.ON_INK_TEXT, wrap=True), 1)
            il.addLayout(rr)
        row.addWidget(inside, 12)
        return band

    def refresh(self):
        from ui.data.results import sources
        from ui.data.study1 import archive_size
        srcs = {s["kind"]: s for s in sources(S.get(S.RESULTS_DIR), S.output_dir())}
        runs = [s for s in sources(S.get(S.RESULTS_DIR), S.output_dir()) if s["kind"] == "run"]
        current = self.scope.currentData()
        self.scope.blockSignals(True)
        self.scope.clear()
        arch = srcs.get("archive")
        n = archive_size(arch["root"])["predictions"] if arch and arch["available"] else 0
        self.scope.addItem(f"Study 1 archive: {n:,} predictions" if n else "Study 1 archive: not found", "study1")
        self.scope.addItem(f"The latest run only: {runs[0]['models'][0]}" + (" (practice run, no model was called)" if runs[0].get("practice") else "") if runs else "The latest run only: no run yet",
                           "latest-run")
        for kind, name in (("study2", "Study 2"), ("study2b", "Study 2b")):        # C6: both closed studies
            self.scope.addItem(name if srcs.get(kind, {}).get("available") else f"{name}: analysis not there", kind)
        self.scope.addItem("Everything in this workspace", "all")
        model = self.scope.model()
        model.item(0).setEnabled(bool(n))
        model.item(1).setEnabled(bool(runs))
        model.item(2).setEnabled(bool(srcs.get("study2", {}).get("available")))
        model.item(3).setEnabled(bool(srcs.get("study2b", {}).get("available")))
        last = self.scope.count() - 1
        idx = self.scope.findData(current) if current else -1
        if idx < 0 or not model.item(idx).isEnabled():
            idx = next((i for i in range(last) if model.item(i).isEnabled()), last)
        self.scope.setCurrentIndex(idx)
        self.scope.blockSignals(False)
        self._update_name()

    def _update_name(self):
        scope = self.scope.currentData() or "study1"
        self.filename.setText(EB.bundle_name(scope))

    def options(self) -> dict:
        return {"print_quality": self.opt_quality.isChecked(), "include_prompts": self.opt_prompts.isChecked(),
                "include_cost": self.opt_cost.isChecked()}

    def _paths(self):
        return dict(results_dir=S.get(S.RESULTS_DIR), runs_dir=S.output_dir())

    def download_project(self, folder=None):
        folder = folder or self.ask_folder()
        if not folder:
            return None
        scope = self.scope.currentData()
        secrets = [k for k in (S.api_key("anthropic"), S.api_key("openrouter")) if k]
        self.go.setEnabled(False)
        dlg = QProgressDialog("Building the project file", None, 0, 8, self)
        dlg.setWindowTitle("Download project")
        dlg.setObjectName("export_progress_dialog")
        dlg.setMinimumDuration(0)
        dlg.setAutoClose(False)
        dlg.setWindowModality(Qt.WindowModal)
        self.progress_dialog = dlg

        def step(text, done, total):
            self.task.step(text, done, total)
            if total and total <= 8:
                dlg.setLabelText(text)
                dlg.setMaximum(total)
                dlg.setValue(done)
            else:
                dlg.setLabelText(f"{text} ({done} of {total})" if total else text)

        def done(path):
            dlg.setValue(dlg.maximum())
            dlg.close()
            self.go.setEnabled(True)
            self.task.finish(f"Saved {Path(path).name} in {show_path(Path(path).parent)}.")
            self.state.mark_exported()
            self.notify(Path(path))

        def failed(msg, _detail):
            dlg.close()
            self.go.setEnabled(True)
            self.task.finish(msg)

        dlg.show()
        self.job = run_task(lambda progress: EB.build_bundle(scope, folder, options=self.options(), progress=progress,
                                                             secrets=secrets, prompts_dir=S.get(S.PROMPTS_DIR),
                                                             **self._paths()),
                            on_step=step, on_done=done, on_failed=self._bundle_failed(failed))
        return self.job

    def _bundle_failed(self, fallback):
        def handler(msg, detail):
            # A BundleError carries its own plain message; show it as it is.
            if "BundleError" in detail:
                line = [l for l in detail.splitlines() if l.startswith("export_bundle.BundleError:")]
                msg = line[-1].split(":", 1)[1].strip() if line else msg
            fallback(msg, detail)
        return handler

    def download_part(self, part, fmt, folder=None):
        folder = folder or self.ask_folder()
        if not folder:
            return None
        scope = self.scope.currentData()

        def done(path):
            self.task.finish(f"Saved {Path(path).name} in {show_path(Path(path).parent)}.")
            self.state.mark_exported()
            self.notify(Path(path))

        self.job = run_task(lambda progress: EB.build_part(scope, part, fmt, folder, progress=progress, **self._paths()),
                            on_step=self.task.step, on_done=done,
                            on_failed=self._bundle_failed(lambda m, d: self.task.finish(m)))
        return self.job

    def _notify(self, path: Path):
        box = QMessageBox(self)
        box.setWindowTitle("Saved")
        box.setText(f"The file is ready:\n{path.name}\n\nin {show_path(path.parent)}")
        show = box.addButton("Show in folder", QMessageBox.ActionRole)
        box.addButton(QMessageBox.Close)
        box.exec()
        if box.clickedButton() is show:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(path.parent)))

    def copy_citation(self):
        QGuiApplication.clipboard().setText(A.citation())
        self.copied.setText("The citation is on the clipboard.")

    def on_show(self):
        self.refresh()
