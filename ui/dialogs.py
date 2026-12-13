"""
The 1.0.0 dialogs, kept with their fields and behaviour and restyled
(docs/ui/FEATURE_MAP.md rows 28, 29, 35, 36).

ModelSelectorDialog reads the public OpenRouter model listing (a free call made
only when the user opens the dialog). It now also keeps the pricing fields of
the chosen model, which the Run screen uses for the running cost.
"""

from __future__ import annotations

import json
import threading
import urllib.request

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout, QHBoxLayout, QHeaderView, QLabel,
    QLineEdit, QTableWidget, QTableWidgetItem, QVBoxLayout,
)

import config as cfg
from ui.widgets.base import button, label


def browse_folder(parent, line_edit, title="Select Directory"):
    d = QFileDialog.getExistingDirectory(parent, title, line_edit.text())
    if d:
        line_edit.setText(d)
        line_edit.editingFinished.emit()


class ModelSelectorDialog(QDialog):
    """Modal dialog to browse and select an OpenRouter model (1.0.0, with pricing kept)."""

    _models_loaded = Signal()
    _models_failed = Signal(str)

    def __init__(self, parent=None, fetch=True):
        super().__init__(parent)
        self.setObjectName("ModelSelectorDialog")
        self.setWindowTitle("Select OpenRouter Model")
        self.setMinimumSize(800, 550)
        self.selected_model_id = None
        self.selected_pricing = None
        self._all_models = []
        self._filtered = []
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)
        search_row = QHBoxLayout()
        search_row.addWidget(label("Search", 12.5, 600))
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Filter by name or ID")
        self.search_edit.setAccessibleName("Filter models by name or ID")
        self.search_edit.textChanged.connect(self._apply_filter)
        search_row.addWidget(self.search_edit, 1)
        layout.addLayout(search_row)
        self.status_label = label("Loading the model list from OpenRouter (a free call)", 13, wrap=True)
        layout.addWidget(self.status_label)
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Model ID", "Name", "Context", "Price (per 1M tokens)"])
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.Stretch)
        hh.setSectionResizeMode(1, QHeaderView.Stretch)
        hh.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSortingEnabled(True)
        self.table.doubleClicked.connect(lambda _: self._on_accept())
        self.table.setVisible(False)
        layout.addWidget(self.table, 1)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self._models_loaded.connect(self._on_models_loaded)
        self._models_failed.connect(self.status_label.setText)
        if fetch:
            threading.Thread(target=self._fetch_models, daemon=True).start()

    def _fetch_models(self):
        try:
            import ssl
            try:
                import certifi
                ssl_ctx = ssl.create_default_context(cafile=certifi.where())
            except ImportError:
                ssl_ctx = ssl.create_default_context()
            req = urllib.request.Request(cfg.OPENROUTER_MODELS_URL, headers={"User-Agent": "Emometria/1.1"})
            resp = urllib.request.urlopen(req, timeout=15, context=ssl_ctx)
            data = json.loads(resp.read().decode()).get("data", [])
            data.sort(key=lambda m: m.get("name", m.get("id", "")).lower())
            self._all_models = data
            self._models_loaded.emit()
        except Exception as e:  # noqa: BLE001
            self._all_models = []
            self._models_failed.emit(f"The model list could not be loaded ({type(e).__name__}). Nothing was "
                                     "changed. Check the internet connection and open this window again.")

    def set_models(self, models: list):
        """Fill the table without a network call (tests)."""
        self._all_models = list(models)
        self._on_models_loaded()

    def _on_models_loaded(self):
        self.status_label.setVisible(False)
        self.table.setVisible(True)
        self._apply_filter(self.search_edit.text())

    def _apply_filter(self, text=""):
        text = (text or "").lower()
        self.table.setSortingEnabled(False)
        filtered = [m for m in self._all_models
                    if text in m.get("id", "").lower() or text in m.get("name", "").lower()]
        self.table.setRowCount(len(filtered))
        for row, m in enumerate(filtered):
            self.table.setItem(row, 0, QTableWidgetItem(m.get("id", "")))
            self.table.setItem(row, 1, QTableWidgetItem(m.get("name", m.get("id", ""))))
            ctx = m.get("context_length", "")
            ctx_item = QTableWidgetItem()
            ctx_item.setData(Qt.DisplayRole, int(ctx) if ctx else 0)
            self.table.setItem(row, 2, ctx_item)
            pricing = m.get("pricing", {})
            prompt_price = float(pricing.get("prompt", "0") or 0) * 1_000_000
            completion_price = float(pricing.get("completion", "0") or 0) * 1_000_000
            self.table.setItem(row, 3, QTableWidgetItem(f"${prompt_price:.2f} / ${completion_price:.2f}"))
        self._filtered = filtered
        self.table.setSortingEnabled(True)

    def _on_accept(self):
        rows = self.table.selectionModel().selectedRows()
        if rows:
            model_id = self.table.item(rows[0].row(), 0).text()
            self.selected_model_id = model_id
            for m in self._all_models:
                if m.get("id") == model_id:
                    p = dict(m.get("pricing") or {})
                    p["model"] = model_id
                    self.selected_pricing = p
                    break
            self.accept()


class VisualizeDialog(QDialog):
    """Format and output folder for the 1.0.0 figure files (Visualize Results, Statistical Plots)."""

    def __init__(self, viz_dir, parent=None, title="Visualize Results"):
        super().__init__(parent)
        self.setObjectName("VisualizeDialog")
        self.setWindowTitle(title)
        self.setMinimumWidth(520)
        layout = QFormLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)
        self.format_combo = QComboBox()
        self.format_combo.addItems(["png", "pdf", "svg"])
        self.format_combo.setAccessibleName("Output format")
        layout.addRow("Output format", self.format_combo)
        self.output_dir_edit = QLineEdit(str(viz_dir))
        self.output_dir_edit.setAccessibleName("Output folder")
        browse = button("Browse", "quiet", name="visualize_browse")
        browse.clicked.connect(lambda: browse_folder(self, self.output_dir_edit, "Select Output Directory"))
        row = QHBoxLayout()
        row.addWidget(self.output_dir_edit, 1)
        row.addWidget(browse)
        layout.addRow("Output folder", row)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)


class CompareModelsDialog(QDialog):
    """Format, output folder and JSON report for the 1.0.0 Compare Models files."""

    def __init__(self, default_output_dir, parent=None):
        super().__init__(parent)
        self.setObjectName("CompareModelsDialog")
        self.setWindowTitle("Compare Models")
        self.setMinimumWidth(520)
        layout = QFormLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)
        self.format_combo = QComboBox()
        self.format_combo.addItems(["png", "pdf", "svg"])
        self.format_combo.setAccessibleName("Output format")
        layout.addRow("Output format", self.format_combo)
        self.output_dir_edit = QLineEdit(str(default_output_dir))
        self.output_dir_edit.setAccessibleName("Output folder")
        browse = button("Browse", "quiet", name="compare_browse")
        browse.clicked.connect(lambda: browse_folder(self, self.output_dir_edit, "Select Output Directory"))
        row = QHBoxLayout()
        row.addWidget(self.output_dir_edit, 1)
        row.addWidget(browse)
        layout.addRow("Output folder", row)
        self.export_report_check = QCheckBox("Export JSON report")
        self.export_report_check.setChecked(True)
        layout.addRow(self.export_report_check)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
