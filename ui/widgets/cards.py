"""Chart and table cards with their downloads (specification Section 6.4, Downloads)."""

from __future__ import annotations

from pathlib import Path

from ui.data.paths import show as show_path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFileDialog, QHeaderView, QMenu, QSizePolicy, QTableWidget, QTableWidgetItem

from ui import chart_style as CS, tokens as T
from ui.charts.export import file_stem, save_chart, save_table, table_of
from ui.widgets.base import Card, button, card_header, label


def guarded_path(path) -> Path:
    """Refuse a download into a Study 1 archive folder or prompts/ (the archive guard)."""
    from ui.data.guard import refuse_protected_output
    refuse_protected_output(Path(path).parent)
    return Path(path)


class Downloads:
    """Where downloads go. Tests replace ask_save to avoid a file dialog."""

    last_dir = None

    @classmethod
    def ask_save(cls, parent, title, default_name, filters):
        start = str(Path(cls.last_dir or Path.home()) / default_name)
        path, _ = QFileDialog.getSaveFileName(parent, title, start, filters)
        if path:
            cls.last_dir = str(Path(path).parent)
        return path


def make_table_widget(t, max_rows=400) -> QTableWidget:
    rows = t.display_rows() if hasattr(t, "display_rows") else []
    w = QTableWidget(min(len(rows), max_rows), len(t.columns))
    w.setHorizontalHeaderLabels([str(c) for c in t.columns])
    w.verticalHeader().setVisible(False)
    w.setEditTriggers(QTableWidget.NoEditTriggers)
    w.setSelectionMode(QTableWidget.ContiguousSelection)
    w.setShowGrid(False)
    w.setAlternatingRowColors(False)
    from ui.reports import _fmt
    for i, r in enumerate(t.rows[:max_rows]):
        for j, v in enumerate(r[:len(t.columns)]):
            item = QTableWidgetItem(_fmt(v))
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            w.setItem(i, j, item)
    hh = w.horizontalHeader()
    hh.setSectionResizeMode(QHeaderView.ResizeToContents)
    hh.setStretchLastSection(True)
    w.resizeRowsToContents()
    h = hh.height() + sum(w.rowHeight(i) for i in range(min(w.rowCount(), 12))) + 6
    w.setMinimumHeight(min(h, 380))
    w.setMaximumHeight(max(min(h, 380), 120) if w.rowCount() > 12 else h)
    w.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
    w.setMinimumWidth(0)
    w.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
    return w


class ResultCard(Card):
    """One output of the Results screen: a chart and/or a table, with the Chart and Table downloads."""

    def __init__(self, spec, data, model=None, parent=None):
        super().__init__(parent, padding=(22, 18, 22, 20), spacing=14)
        self.spec, self.data, self.model = spec, data, model
        self.setObjectName(spec.id)
        actions = []
        if spec.draw is not None:
            self.chart_btn = button("Chart", "quiet", icon="download", name=f"{spec.id}_chart",
                                    tip="Download this chart as PNG (300 dpi), SVG or PDF")
            menu = QMenu(self.chart_btn)
            for fmt, text in (("png", "PNG, 300 dpi"), ("svg", "SVG"), ("pdf", "PDF")):
                menu.addAction(text, lambda f=fmt: self.download_chart(f))
            self.chart_btn.setMenu(menu)
            actions.append(self.chart_btn)
        if spec.table is not None:
            self.table_btn = button("Table", "quiet", icon="table", name=f"{spec.id}_table",
                                    tip="Download this table as Excel or CSV")
            menu = QMenu(self.table_btn)
            menu.addAction("Excel", lambda: self.download_table("xlsx"))
            menu.addAction("CSV", lambda: self.download_table("csv"))
            self.table_btn.setMenu(menu)
            actions.append(self.table_btn)
        self.lay.addWidget(card_header(spec.title, self._subtitle(), actions=actions))
        self.message = label("", 12.5, colour=T.MUTED, wrap=True)
        self.message.setVisible(False)
        if spec.draw is not None:
            from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
            import matplotlib
            self.figure = CS.figure(700, spec.height)
            with matplotlib.rc_context(CS.rc()):
                spec.draw(self.figure, data, model)
            CS.apply_fonts(self.figure)
            self.canvas = FigureCanvasQTAgg(self.figure)
            self.canvas.setMinimumHeight(spec.height)
            self.canvas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            self.canvas.setAccessibleName(f"Chart: {spec.title}")
            self.lay.addWidget(self.canvas)
        elif spec.table is not None:
            show = spec.extra.get("display")
            self.table = make_table_widget(show(data, model) if show else spec.table(data, model))
            self.table.setAccessibleName(f"Table: {spec.title}")
            self.lay.addWidget(self.table)
        self.lay.addWidget(self.message)
        self.lay.addStretch(1)

    def _subtitle(self):
        from ui.charts.export import subtitle_for
        return subtitle_for(self.spec, self.data, self.model)

    def _say(self, text):
        self.message.setText(text)
        self.message.setVisible(True)

    def download_chart(self, fmt: str, path=None):
        name = f"{file_stem(self.spec, self.data, self.model)}.{fmt}"
        path = path or Downloads.ask_save(self, "Save the chart", name, f"{fmt.upper()} (*.{fmt})")
        if not path:
            return None
        try:
            guarded_path(path)
            out = save_chart(self.spec, self.data, self.model, path, fmt)
        except Exception as e:  # noqa: BLE001
            from ui.data.messages import describe_exception
            text = str(e) if type(e).__name__ == "ArchiveWriteRefused" else \
                f"The chart was not saved: {describe_exception(e)}."
            self._say(text)
            return None
        self._say(f"Saved {Path(out).name} in {show_path(Path(out).parent)}.")
        return out

    def download_table(self, fmt: str, path=None):
        t = table_of(self.spec, self.data, self.model)
        path = path or Downloads.ask_save(self, "Save the table", f"{t.name}.{fmt}",
                                          "Excel (*.xlsx)" if fmt == "xlsx" else "CSV (*.csv)")
        if not path:
            return None
        try:
            guarded_path(path)
            out = save_table(self.spec, self.data, self.model, path, fmt)
        except Exception as e:  # noqa: BLE001
            from ui.data.messages import describe_exception
            text = str(e) if type(e).__name__ == "ArchiveWriteRefused" else \
                f"The table was not saved: {describe_exception(e)}."
            self._say(text)
            return None
        self._say(f"Saved {Path(out).name} in {show_path(Path(out).parent)}.")
        return out
