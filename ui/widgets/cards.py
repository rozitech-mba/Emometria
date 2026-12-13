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
    refuse_protected_output(Path(path))   # the file itself, which may be a link (Codex review of 1.1.0)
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


FIRST_ROWS = 12


class AutoTable(QTableWidget):
    """A table that is never cut and never scrolls inside its card (round 2, D1 to D3).

    Every cell is the display string of ui.format. Numeric columns are sized to their content and right-aligned
    with their header; the first text column takes the rest of the width and wraps. The height follows the rows;
    a long table shows its first rows until "Show all rows" is pressed.
    """

    def __init__(self, t, parent=None):
        rows = t.display_rows() if hasattr(t, "display_rows") else []
        cols = t.headers() if hasattr(t, "headers") else [str(c) for c in t.columns]
        super().__init__(len(rows), len(cols), parent)
        self.all_rows = False
        self.setHorizontalHeaderLabels(cols)
        self.verticalHeader().setVisible(False)
        self.setEditTriggers(QTableWidget.NoEditTriggers)
        self.setSelectionMode(QTableWidget.ContiguousSelection)
        self.setShowGrid(False)
        self.setWordWrap(True)
        self.setTextElideMode(Qt.ElideNone)          # E2: no cell is cut with an ellipsis
        self.setCornerButtonEnabled(False)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        from numbers import Number
        numeric = []
        for j, c in enumerate(t.columns):
            vals = [r[j] for r in t.rows if j < len(r)]
            kind = t.kind(c) if hasattr(t, "kind") else "text"
            numeric.append(kind not in ("text", None) or (bool(vals) and all(
                v is None or (isinstance(v, Number) and not isinstance(v, bool)) for v in vals)
                and any(v is not None for v in vals)))
        self.numeric = numeric
        for i, r in enumerate(rows):
            for j, text in enumerate(r[:len(cols)]):
                item = QTableWidgetItem(text)
                item.setTextAlignment((Qt.AlignRight if numeric[j] else Qt.AlignLeft) | Qt.AlignVCenter)
                self.setItem(i, j, item)
        for j, c in enumerate(cols):
            h = QTableWidgetItem(c)
            h.setTextAlignment((Qt.AlignRight if numeric[j] else Qt.AlignLeft) | Qt.AlignVCenter)
            self.setHorizontalHeaderItem(j, h)
        hh = self.horizontalHeader()
        hh.setStretchLastSection(False)
        self.wrap_col = max(range(len(cols)), key=lambda j: (not numeric[j],
                                                             max([len(r[j]) for r in rows] + [0])))
        for j in range(len(cols)):
            hh.setSectionResizeMode(j, QHeaderView.ResizeToContents)
        # E8: a table is as wide as its content needs; only when the card is narrower does the longest text
        # column wrap
        self.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)
        self.setMinimumWidth(0)
        self.natural = self._natural_width()
        self._pending_rows = False
        hh.sectionResized.connect(lambda *_: self._schedule_rows())   # a column that changes width reflows its rows
        self.refit()

    def _schedule_rows(self):
        if not self._pending_rows:
            self._pending_rows = True
            from PySide6.QtCore import QTimer
            QTimer.singleShot(0, self._rows_after_layout)

    def _natural_width(self) -> int:
        """The width of the columns sized to their content, as the header lays them out (padding included)."""
        hh = self.horizontalHeader()
        for j in range(self.columnCount()):
            hh.setSectionResizeMode(j, QHeaderView.ResizeToContents)
        hh.resizeSections(QHeaderView.ResizeToContents)
        return hh.length()

    def showEvent(self, e):  # noqa: N802 (Qt name)
        super().showEvent(e)
        natural = self._natural_width()           # after the style sheet is applied
        if natural != self.natural:
            self.natural = natural
            self.updateGeometry()
        self.refit()

    def sizeHint(self):  # noqa: N802 (Qt name)
        from PySide6.QtCore import QSize
        return QSize(self.natural + 2 * self.frameWidth() + 2, super().sizeHint().height())

    def _fit_columns(self):
        """Columns sized to their content; only when the card is narrower does the longest text column wrap."""
        hh = self.horizontalHeader()
        natural = self._natural_width()
        if natural != self.natural:
            self.natural = natural
            self.updateGeometry()
        if self.viewport().width() < self.natural - 1:
            hh.setSectionResizeMode(self.wrap_col, QHeaderView.Stretch)

    def needs_more(self) -> bool:
        return self.rowCount() > FIRST_ROWS

    def show_all(self, on: bool = True):
        self.all_rows = on
        self.refit()

    def refit(self):
        self._fit_columns()
        self._fit_rows()
        shown = self.rowCount() if (self.all_rows or not self.needs_more()) else FIRST_ROWS
        for i in range(self.rowCount()):
            self.setRowHidden(i, i >= shown)
        h = self.horizontalHeader().height() + sum(self.rowHeight(i) for i in range(shown)) + 4
        self.setFixedHeight(h)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.refit()
        from PySide6.QtCore import QTimer
        QTimer.singleShot(0, self._rows_after_layout)    # the stretched column has its width only after this

    def _fit_rows(self):
        """Row heights for the text as it is drawn: the column width less the 12 px padding on each side (Qt's own
        row sizing leaves the style sheet padding out, which cut the last line of a wrapped cell)."""
        from PySide6.QtCore import QRect
        fm = self.fontMetrics()
        hh = self.horizontalHeader()
        for i in range(self.rowCount()):
            need = fm.height()
            for j in range(self.columnCount()):
                item = self.item(i, j)
                if item is None or not item.text():
                    continue
                w = max(1, hh.sectionSize(j) - 24)
                need = max(need, fm.boundingRect(QRect(0, 0, w, 100000), Qt.TextWordWrap, item.text()).height())
            self.setRowHeight(i, need + 12)

    def _rows_after_layout(self):
        self._pending_rows = False
        self._fit_rows()
        shown = self.rowCount() if (self.all_rows or not self.needs_more()) else FIRST_ROWS
        h = self.horizontalHeader().height() + sum(self.rowHeight(i) for i in range(shown)) + 4
        if h != self.height():
            self.setFixedHeight(h)

    def content_width(self) -> int:
        return sum(self.horizontalHeader().sectionSize(j) for j in range(self.columnCount()))


def make_table_widget(t, max_rows=None) -> QTableWidget:
    return AutoTable(t)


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
            self.lay.addWidget(self.table, 0, Qt.AlignLeft)
            if self.table.needs_more():
                self.more = button(f"Show all rows ({self.table.rowCount():,})", "quiet", name=f"{spec.id}_all_rows")
                self.more.setCheckable(True)
                self.more.toggled.connect(lambda on: (self.table.show_all(on), self.more.setText(
                    "Show the first rows" if on else f"Show all rows ({self.table.rowCount():,})")))
                self.lay.addWidget(self.more, 0, Qt.AlignLeft)
        self.lay.addWidget(self.message)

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
