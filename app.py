"""
Emometria — Desktop GUI (PySide6)
"""

import json
import os
import sys
import threading
import queue
from pathlib import Path

from dotenv import load_dotenv
from PySide6.QtCore import Qt, Signal, QObject, QSettings, QThread, QMutex, QMutexLocker
from PySide6.QtGui import QFont, QTextCursor, QColor
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGroupBox, QLabel, QComboBox, QSpinBox, QCheckBox, QPushButton,
    QTextEdit, QPlainTextEdit, QTabWidget, QDialog, QLineEdit,
    QFormLayout, QDialogButtonBox, QFileDialog, QProgressBar,
    QSplitter, QMessageBox, QStackedWidget, QTableWidget,
    QTableWidgetItem, QHeaderView,
)

load_dotenv()

from run_experiment import (
    CULTURES, CONDITIONS, VALID_EMOTIONS, CLASSIFICATION_INSTRUCTION,
    load_system_prompts, build_request, call_api, read_json, model_subdir,
)
from analyse_results import load_results as load_analysis_results, analyse, print_report
from visualize_results import (
    setup_style, load_results as load_viz_results, validate_results,
    plot_grouped_accuracy, plot_marginal_gains, plot_accuracy_trend,
    plot_confusion_matrix, plot_error_severity, plot_per_emotion_accuracy,
    plot_summary_table, CULTURES_ORDER, CULTURE_LABELS as VIZ_CULTURE_LABELS,
)

from statistical_analysis import (
    load_results as load_stat_results, run_analysis as run_stat_analysis,
)
from statistical_visualization import (
    setup_style as stat_setup_style,
    plot_forest, plot_effect_sizes, plot_trend_significance,
    plot_omnibus_summary, plot_contrast_detail,
)
from compare_models import (
    discover_models, analyse_per_model, model_agreement, item_difficulty,
    condition_interaction, best_model_per_slot, build_report,
    setup_style as compare_setup_style, print_completeness_grid,
    print_cost_summary, print_rankings,
    fig_accuracy_grid, fig_model_by_condition, fig_enrichment_gain,
    fig_slope_chart, fig_marginal_heatmap, fig_agreement_matrix,
    fig_item_difficulty, fig_summary_table,
)

import anthropic
import requests
import urllib.request
from html import escape as _esc

from __about__ import (
    APP_NAME, VERSION, DESCRIPTION, NAME_MEANING, AUTHORSHIP,
    ACADEMIC_CONTEXT, BENCHMARK_CREDIT, LICENSE, REPOSITORY, AI_NOTE,
)
import config as cfg  # aliased: 'config' is used as a local dict name throughout this module

BASE_DIR = Path(__file__).parent


# ---------------------------------------------------------------------------
# Signal bridge: worker thread -> GUI
# ---------------------------------------------------------------------------
class LogBridge(QObject):
    message = Signal(str)
    progress = Signal(int, int)  # current, total
    finished = Signal()
    error = Signal(str)


# ---------------------------------------------------------------------------
# Work item for the thread pool
# ---------------------------------------------------------------------------
class WorkItem:
    """Represents a single API call to be made."""
    def __init__(self, index, condition, culture_key, country, question,
                 gold_emotion, system_prompts, extra=None):
        self.index = index              # position in result list
        self.condition = condition
        self.culture_key = culture_key
        self.country = country
        self.question = question
        self.gold_emotion = gold_emotion
        self.system_prompts = system_prompts
        self.extra = extra or {}        # e.g. gold_sentiment, old_pred for rerun


class WorkResult:
    """Result from a completed API call."""
    def __init__(self, work_item, predicted, usage):
        self.work_item = work_item
        self.predicted = predicted
        self.usage = usage


# ---------------------------------------------------------------------------
# ApiWorker — QThread that pulls from a shared queue
# ---------------------------------------------------------------------------
class ApiWorker(QThread):
    result_ready = Signal(object)  # emits WorkResult

    def __init__(self, work_queue, client, dry_run, stop_flag,
                 provider="anthropic", model=cfg.DEFAULT_MODEL, parent=None):
        super().__init__(parent)
        self._queue = work_queue
        self._client = client
        self._dry_run = dry_run
        self._stop_flag = stop_flag
        self._provider = provider
        self._model = model

    def run(self):
        while not self._stop_flag():
            try:
                item = self._queue.get(timeout=0.1)
            except queue.Empty:
                continue

            if item is None:  # poison pill
                break

            req = build_request(
                condition=item.condition,
                culture_key=item.culture_key,
                question=item.question,
                country=item.country,
                system_prompts=item.system_prompts,
            )

            if self._dry_run:
                predicted = "DRYRUN"
                usage = {"input_tokens": 0, "output_tokens": 0,
                         "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0}
            else:
                predicted, usage = call_api(
                    self._client, req["system"], req["messages"],
                    provider=self._provider, model=self._model,
                )

            self.result_ready.emit(WorkResult(item, predicted, usage))


# ---------------------------------------------------------------------------
# OpenRouter model selector dialog
# ---------------------------------------------------------------------------
class ModelSelectorDialog(QDialog):
    """Modal dialog to browse and select an OpenRouter model."""

    _models_loaded = Signal()
    _models_failed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Select OpenRouter Model")
        self.setMinimumSize(800, 550)
        self.selected_model_id = None
        self._all_models = []
        self._filtered = []

        layout = QVBoxLayout(self)

        # Search bar
        search_row = QHBoxLayout()
        search_row.addWidget(QLabel("Search:"))
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Filter by name or ID...")
        self.search_edit.textChanged.connect(self._apply_filter)
        search_row.addWidget(self.search_edit)
        layout.addLayout(search_row)

        # Status label
        self.status_label = QLabel("Loading models...")
        layout.addWidget(self.status_label)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Model ID", "Name", "Context", "Price (per 1M tokens)"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSortingEnabled(True)
        self.table.doubleClicked.connect(self._on_double_click)
        self.table.setVisible(False)
        layout.addWidget(self.table)

        # OK / Cancel
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        # Connect signals
        self._models_loaded.connect(self._on_models_loaded)
        self._models_failed.connect(lambda msg: self.status_label.setText(msg))

        # Fetch models in background thread
        threading.Thread(target=self._fetch_models, daemon=True).start()

    def _fetch_models(self):
        try:
            import ssl
            try:
                import certifi
                ssl_ctx = ssl.create_default_context(cafile=certifi.where())
            except ImportError:
                ssl_ctx = ssl.create_default_context()
            req = urllib.request.Request(
                cfg.OPENROUTER_MODELS_URL,
                headers={"User-Agent": "Emometria/1.0"},
            )
            resp = urllib.request.urlopen(req, timeout=15, context=ssl_ctx)
            data = json.loads(resp.read().decode()).get("data", [])
            data.sort(key=lambda m: m.get("name", m.get("id", "")).lower())
            self._all_models = data
            self._models_loaded.emit()
        except Exception as e:
            self._all_models = []
            self._models_failed.emit(f"Failed to fetch models: {e}")

    def _on_models_loaded(self):
        self.status_label.setVisible(False)
        self.table.setVisible(True)
        self._apply_filter("")

    def _apply_filter(self, text=""):
        text = text.lower()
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
            self.table.setItem(row, 3, QTableWidgetItem(
                f"${prompt_price:.2f} / ${completion_price:.2f}"))
        self._filtered = filtered
        self.table.setSortingEnabled(True)

    def _on_double_click(self, index):
        self._on_accept()

    def _on_accept(self):
        rows = self.table.selectionModel().selectedRows()
        if rows:
            row = rows[0].row()
            model_id = self.table.item(row, 0).text()
            self.selected_model_id = model_id
            self.accept()


# ---------------------------------------------------------------------------
# Settings dialog
# ---------------------------------------------------------------------------
class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.setMinimumWidth(500)

        settings = QSettings("Emometria", "Emometria")

        layout = QFormLayout(self)

        # --- Provider selector ---
        self.provider_combo = QComboBox()
        self.provider_combo.addItem("Anthropic", "anthropic")
        self.provider_combo.addItem("OpenRouter", "openrouter")
        saved_provider = settings.value("provider", "anthropic")
        idx = self.provider_combo.findData(saved_provider)
        if idx >= 0:
            self.provider_combo.setCurrentIndex(idx)
        self.provider_combo.currentIndexChanged.connect(self._on_provider_changed)
        layout.addRow("Provider:", self.provider_combo)

        # --- Anthropic API key ---
        self.api_key_edit = QLineEdit()
        self.api_key_edit.setEchoMode(QLineEdit.Password)
        self.api_key_edit.setPlaceholderText("sk-ant-...")
        saved_key = settings.value("api_key", os.environ.get("ANTHROPIC_API_KEY", ""))
        self.api_key_edit.setText(saved_key)
        self.api_key_label = QLabel("Anthropic API Key:")
        layout.addRow(self.api_key_label, self.api_key_edit)

        # --- OpenRouter section ---
        self.openrouter_key_edit = QLineEdit()
        self.openrouter_key_edit.setEchoMode(QLineEdit.Password)
        self.openrouter_key_edit.setPlaceholderText("sk-or-...")
        self.openrouter_key_edit.setText(settings.value("openrouter_api_key", ""))
        self.openrouter_key_label = QLabel("OpenRouter API Key:")
        layout.addRow(self.openrouter_key_label, self.openrouter_key_edit)

        self.model_label = QLabel(settings.value("openrouter_model", "No model selected"))
        self.model_select_btn = QPushButton("Select Model...")
        self.model_select_btn.clicked.connect(self._on_select_model)
        model_row = QHBoxLayout()
        model_row.addWidget(self.model_label, 1)
        model_row.addWidget(self.model_select_btn)
        self.model_row_label = QLabel("Model:")
        layout.addRow(self.model_row_label, model_row)

        # --- Common settings ---
        self.parallel_spin = QSpinBox()
        self.parallel_spin.setRange(1, 10)
        self.parallel_spin.setValue(int(settings.value("parallel_requests", 1)))
        layout.addRow("Parallel requests:", self.parallel_spin)

        self.data_dir_edit = QLineEdit()
        self.data_dir_edit.setText(settings.value("data_dir", str(BASE_DIR / "data")))
        data_browse = QPushButton("Browse...")
        data_browse.clicked.connect(lambda: self._browse(self.data_dir_edit))
        data_row = QHBoxLayout()
        data_row.addWidget(self.data_dir_edit)
        data_row.addWidget(data_browse)
        layout.addRow("Data Directory:", data_row)

        self.prompts_dir_edit = QLineEdit()
        self.prompts_dir_edit.setText(settings.value("prompts_dir", str(BASE_DIR / "prompts")))
        prompts_browse = QPushButton("Browse...")
        prompts_browse.clicked.connect(lambda: self._browse(self.prompts_dir_edit))
        prompts_row = QHBoxLayout()
        prompts_row.addWidget(self.prompts_dir_edit)
        prompts_row.addWidget(prompts_browse)
        layout.addRow("Prompts Directory:", prompts_row)

        self.output_dir_edit = QLineEdit()
        self.output_dir_edit.setText(settings.value("output_dir", str(BASE_DIR / "results")))
        output_browse = QPushButton("Browse...")
        output_browse.clicked.connect(lambda: self._browse(self.output_dir_edit))
        output_row = QHBoxLayout()
        output_row.addWidget(self.output_dir_edit)
        output_row.addWidget(output_browse)
        layout.addRow("Results Directory:", output_row)

        self.viz_dir_edit = QLineEdit()
        self.viz_dir_edit.setText(settings.value("viz_dir", str(BASE_DIR / "visuals")))
        viz_browse = QPushButton("Browse...")
        viz_browse.clicked.connect(lambda: self._browse(self.viz_dir_edit))
        viz_row = QHBoxLayout()
        viz_row.addWidget(self.viz_dir_edit)
        viz_row.addWidget(viz_browse)
        layout.addRow("Visualization Directory:", viz_row)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

        # Set initial visibility
        self._on_provider_changed()

    def _on_provider_changed(self):
        is_openrouter = self.provider_combo.currentData() == "openrouter"
        # Anthropic fields
        self.api_key_label.setVisible(not is_openrouter)
        self.api_key_edit.setVisible(not is_openrouter)
        # OpenRouter fields
        self.openrouter_key_label.setVisible(is_openrouter)
        self.openrouter_key_edit.setVisible(is_openrouter)
        self.model_row_label.setVisible(is_openrouter)
        self.model_label.setVisible(is_openrouter)
        self.model_select_btn.setVisible(is_openrouter)

    def _on_select_model(self):
        dlg = ModelSelectorDialog(self)
        if dlg.exec() == QDialog.Accepted and dlg.selected_model_id:
            self.model_label.setText(dlg.selected_model_id)

    def _browse(self, line_edit):
        d = QFileDialog.getExistingDirectory(self, "Select Directory", line_edit.text())
        if d:
            line_edit.setText(d)

    def accept(self):
        settings = QSettings("Emometria", "Emometria")
        settings.setValue("provider", self.provider_combo.currentData())
        settings.setValue("api_key", self.api_key_edit.text())
        settings.setValue("openrouter_api_key", self.openrouter_key_edit.text())
        settings.setValue("openrouter_model", self.model_label.text())
        settings.setValue("parallel_requests", self.parallel_spin.value())
        settings.setValue("data_dir", self.data_dir_edit.text())
        settings.setValue("prompts_dir", self.prompts_dir_edit.text())
        settings.setValue("output_dir", self.output_dir_edit.text())
        settings.setValue("viz_dir", self.viz_dir_edit.text())
        super().accept()


# ---------------------------------------------------------------------------
# Visualize dialog
# ---------------------------------------------------------------------------
class VisualizeDialog(QDialog):
    def __init__(self, viz_dir, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Visualize Results")
        self.setMinimumWidth(450)

        layout = QFormLayout(self)

        # Format picker
        self.format_combo = QComboBox()
        self.format_combo.addItems(["png", "pdf", "svg"])
        layout.addRow("Output format:", self.format_combo)

        # Output directory
        self.output_dir_edit = QLineEdit()
        self.output_dir_edit.setText(str(viz_dir))
        browse_btn = QPushButton("Browse...")
        browse_btn.clicked.connect(self._browse)
        dir_row = QHBoxLayout()
        dir_row.addWidget(self.output_dir_edit)
        dir_row.addWidget(browse_btn)
        layout.addRow("Output directory:", dir_row)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def _browse(self):
        d = QFileDialog.getExistingDirectory(self, "Select Output Directory", self.output_dir_edit.text())
        if d:
            self.output_dir_edit.setText(d)


# ---------------------------------------------------------------------------
# Compare Models dialog
# ---------------------------------------------------------------------------
class CompareModelsDialog(QDialog):
    def __init__(self, default_output_dir, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Compare Models")
        self.setMinimumWidth(450)

        layout = QFormLayout(self)

        # Format picker
        self.format_combo = QComboBox()
        self.format_combo.addItems(["png", "pdf", "svg"])
        layout.addRow("Output format:", self.format_combo)

        # Output directory
        self.output_dir_edit = QLineEdit()
        self.output_dir_edit.setText(str(default_output_dir))
        browse_btn = QPushButton("Browse...")
        browse_btn.clicked.connect(self._browse)
        dir_row = QHBoxLayout()
        dir_row.addWidget(self.output_dir_edit)
        dir_row.addWidget(browse_btn)
        layout.addRow("Output directory:", dir_row)

        # Export JSON report checkbox
        self.export_report_check = QCheckBox("Export JSON report")
        self.export_report_check.setChecked(True)
        layout.addRow(self.export_report_check)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def _browse(self):
        d = QFileDialog.getExistingDirectory(self, "Select Output Directory", self.output_dir_edit.text())
        if d:
            self.output_dir_edit.setText(d)


# ---------------------------------------------------------------------------
# About panel (read-only; all text sourced from __about__.py)
# ---------------------------------------------------------------------------
class AboutDialog(QDialog):
    """Read-only 'About' panel. All text is sourced from __about__.py."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"About {APP_NAME}")
        self.setMinimumWidth(560)

        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        title = QLabel(APP_NAME)
        tf = QFont()
        tf.setPointSize(20)
        tf.setBold(True)
        title.setFont(tf)
        layout.addWidget(title)

        version = QLabel(f"Version {VERSION}")
        version.setStyleSheet("color: #9aa0a6;")
        layout.addWidget(version)

        def section(heading, body):
            h = QLabel(heading)
            hf = QFont()
            hf.setBold(True)
            h.setFont(hf)
            h.setStyleSheet("color: #c0c0c0; margin-top: 6px;")
            layout.addWidget(h)
            b = QLabel(body)
            b.setWordWrap(True)
            b.setTextInteractionFlags(
                Qt.TextSelectableByMouse | Qt.LinksAccessibleByMouse)
            b.setOpenExternalLinks(True)
            layout.addWidget(b)

        section("Description", DESCRIPTION)
        section("Name", NAME_MEANING)
        section("Authorship", AUTHORSHIP)
        section("Academic context", ACADEMIC_CONTEXT)
        section("Benchmark credit", BENCHMARK_CREDIT)
        section("Licence", LICENSE)
        section("Repository",
                f'<a href="{REPOSITORY}" style="color:#5096dc;">{REPOSITORY}</a>')
        section("AI-assisted development", AI_NOTE)

        buttons = QDialogButtonBox(QDialogButtonBox.Close)
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self.accept)
        layout.addWidget(buttons)


# ---------------------------------------------------------------------------
# Main window
# ---------------------------------------------------------------------------
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} {VERSION}")
        self.setMinimumSize(900, 700)
        self._running = False
        self._stop_requested = False
        self._workers = []
        self._results_mutex = QMutex()

        self.bridge = LogBridge()
        self.bridge.message.connect(self._append_log)
        self.bridge.progress.connect(self._update_progress)
        self.bridge.finished.connect(self._on_finished)
        self.bridge.error.connect(self._on_error)

        self._build_ui()
        self._load_prompts()

    # ----- UI construction -----

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)

        # Top bar
        top_bar = QHBoxLayout()
        about_btn = QPushButton("About")
        about_btn.clicked.connect(self._open_about)
        settings_btn = QPushButton("Settings")
        settings_btn.clicked.connect(self._open_settings)
        top_bar.addStretch()
        top_bar.addWidget(about_btn)
        top_bar.addWidget(settings_btn)
        root.addLayout(top_bar)

        splitter = QSplitter(Qt.Vertical)
        root.addWidget(splitter, stretch=1)

        # --- Upper: controls + prompts tabs ---
        upper = QWidget()
        upper_layout = QHBoxLayout(upper)
        upper_layout.setContentsMargins(0, 0, 0, 0)

        # Controls panel
        controls_box = QGroupBox("Experiment Controls")
        controls_layout = QVBoxLayout(controls_box)

        # Culture
        culture_layout = QHBoxLayout()
        culture_layout.addWidget(QLabel("Culture:"))
        self.culture_combo = QComboBox()
        self.culture_combo.addItem("All cultures", None)
        for key, info in CULTURES.items():
            self.culture_combo.addItem(f"{key} ({info['country']})", key)
        culture_layout.addWidget(self.culture_combo, stretch=1)
        controls_layout.addLayout(culture_layout)

        # Condition
        cond_layout = QHBoxLayout()
        cond_layout.addWidget(QLabel("Condition:"))
        self.condition_combo = QComboBox()
        self.condition_combo.addItem("All conditions", None)
        cond_labels = {
            1: "1 - No context",
            2: "2 - Country label",
            3: "3 - Rich prompt (uncited)",
            4: "4 - Rich prompt (cited)",
        }
        for c in CONDITIONS:
            self.condition_combo.addItem(cond_labels[c], c)
        cond_layout.addWidget(self.condition_combo, stretch=1)
        controls_layout.addLayout(cond_layout)

        # Max items
        max_layout = QHBoxLayout()
        max_layout.addWidget(QLabel("Max items:"))
        self.max_items_spin = QSpinBox()
        self.max_items_spin.setRange(0, 99999)
        self.max_items_spin.setSpecialValueText("All")
        self.max_items_spin.setValue(0)
        max_layout.addWidget(self.max_items_spin, stretch=1)
        controls_layout.addLayout(max_layout)

        # Checkboxes
        self.dry_run_check = QCheckBox("Dry run (no API calls)")
        controls_layout.addWidget(self.dry_run_check)
        self.overwrite_check = QCheckBox("Overwrite existing results")
        controls_layout.addWidget(self.overwrite_check)
        self.rerun_invalid_check = QCheckBox("Rerun invalid predictions only")
        controls_layout.addWidget(self.rerun_invalid_check)

        # Classification instruction
        controls_layout.addWidget(QLabel("Classification instruction:"))
        self.instruction_edit = QPlainTextEdit()
        self.instruction_edit.setPlainText(CLASSIFICATION_INSTRUCTION)
        self.instruction_edit.setMaximumHeight(100)
        mono = QFont("Consolas", 9)
        self.instruction_edit.setFont(mono)
        controls_layout.addWidget(self.instruction_edit)

        controls_layout.addStretch()

        # Run / Stop buttons
        btn_layout = QHBoxLayout()
        self.run_btn = QPushButton("Run Experiment")
        self.run_btn.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; font-weight: bold; padding: 8px; }")
        self.run_btn.clicked.connect(self._on_run)
        self.stop_btn = QPushButton("Stop")
        self.stop_btn.setStyleSheet("QPushButton { background-color: #f44336; color: white; font-weight: bold; padding: 8px; }")
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self._on_stop)
        btn_layout.addWidget(self.run_btn)
        btn_layout.addWidget(self.stop_btn)
        controls_layout.addLayout(btn_layout)

        # Analyse / Visualize buttons
        tool_btn_layout = QHBoxLayout()
        self.analyse_btn = QPushButton("Analyse Results")
        self.analyse_btn.setStyleSheet(
            "QPushButton { background-color: #7B1FA2; color: white; font-weight: bold; padding: 8px; }"
            "QPushButton:disabled { background-color: #555; color: #888; }")
        self.analyse_btn.clicked.connect(self._on_analyse)
        self.visualize_btn = QPushButton("Visualize Results")
        self.visualize_btn.setStyleSheet(
            "QPushButton { background-color: #0288D1; color: white; font-weight: bold; padding: 8px; }"
            "QPushButton:disabled { background-color: #555; color: #888; }")
        self.visualize_btn.clicked.connect(self._on_visualize)
        tool_btn_layout.addWidget(self.analyse_btn)
        tool_btn_layout.addWidget(self.visualize_btn)
        controls_layout.addLayout(tool_btn_layout)

        # Statistical Analysis / Visualization buttons
        stat_btn_layout = QHBoxLayout()
        self.stat_analysis_btn = QPushButton("Statistical Analysis")
        self.stat_analysis_btn.setStyleSheet(
            "QPushButton { background-color: #455A64; color: white; font-weight: bold; padding: 8px; }"
            "QPushButton:disabled { background-color: #555; color: #888; }")
        self.stat_analysis_btn.clicked.connect(self._on_stat_analysis)
        self.stat_viz_btn = QPushButton("Statistical Plots")
        self.stat_viz_btn.setStyleSheet(
            "QPushButton { background-color: #00695C; color: white; font-weight: bold; padding: 8px; }"
            "QPushButton:disabled { background-color: #555; color: #888; }")
        self.stat_viz_btn.clicked.connect(self._on_stat_viz)
        stat_btn_layout.addWidget(self.stat_analysis_btn)
        stat_btn_layout.addWidget(self.stat_viz_btn)
        controls_layout.addLayout(stat_btn_layout)

        # Compare Models button
        self.compare_models_btn = QPushButton("Compare Models")
        self.compare_models_btn.setStyleSheet(
            "QPushButton { background-color: #BF360C; color: white; font-weight: bold; padding: 8px; }"
            "QPushButton:disabled { background-color: #555; color: #888; }")
        self.compare_models_btn.clicked.connect(self._on_compare_models)
        controls_layout.addWidget(self.compare_models_btn)

        upper_layout.addWidget(controls_box)

        # Prompts panel: tabs by country, dropdown for variant within each
        prompts_box = QGroupBox("System Prompts")
        prompts_layout = QVBoxLayout(prompts_box)

        # Save bar
        save_bar = QHBoxLayout()
        self.save_prompts_btn = QPushButton("Save Prompts")
        self.save_prompts_btn.setEnabled(False)
        self.save_prompts_btn.setStyleSheet(
            "QPushButton { padding: 6px 16px; font-weight: bold; }"
            "QPushButton:disabled { color: #666; }")
        self.save_prompts_btn.clicked.connect(self._on_save_prompts)
        self.unsaved_label = QLabel("")
        self.unsaved_label.setStyleSheet("color: #FF9800;")
        save_bar.addWidget(self.save_prompts_btn)
        save_bar.addWidget(self.unsaved_label)
        save_bar.addStretch()
        prompts_layout.addLayout(save_bar)

        self.prompts_tab = QTabWidget()
        prompts_layout.addWidget(self.prompts_tab)

        upper_layout.addWidget(prompts_box, stretch=1)

        splitter.addWidget(upper)

        # --- Lower: log + progress ---
        lower = QWidget()
        lower_layout = QVBoxLayout(lower)
        lower_layout.setContentsMargins(0, 0, 0, 0)

        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(True)
        lower_layout.addWidget(self.progress_bar)

        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setFont(QFont("Consolas", 9))
        lower_layout.addWidget(self.log_view)

        splitter.addWidget(lower)
        splitter.setSizes([350, 350])

    # ----- Prompt loading / saving / dirty tracking -----

    PROMPT_KEYS = {
        "english": "usa", "german": "germany", "arabic": "uae",
        "amharic": "ethiopia", "hindi": "india", "spanish": "mexico",
    }

    PROMPT_VARIANTS = [
        ("Cond 1 — No context", None),
        ("Cond 2 — Country label", None),
        ("Cond 3 — Rich (uncited)", "uncited"),
        ("Cond 4 — Rich (cited)", "cited"),
    ]

    def _load_prompts(self):
        self.prompts_tab.clear()
        # {(culture, variant): editor}  — only for file-backed variants (uncited/cited)
        self._prompt_editors = {}
        # {(culture, variant): saved_text}  — snapshot at load time
        self._prompt_saved = {}
        # {(culture, variant): dirty bool}
        self._prompt_dirty = {}
        # per-tab widgets: {culture: (combo, stacked_widget)}
        self._prompt_tabs = {}

        settings = QSettings("Emometria", "Emometria")
        prompts_dir = Path(settings.value("prompts_dir", str(BASE_DIR / "prompts")))
        mono = QFont("Consolas", 9)

        for culture_key, prefix in self.PROMPT_KEYS.items():
            country = CULTURES[culture_key]["country"]
            tab = QWidget()
            tab_layout = QVBoxLayout(tab)
            tab_layout.setContentsMargins(4, 4, 4, 4)

            combo = QComboBox()
            stack = QStackedWidget()

            for label, variant in self.PROMPT_VARIANTS:
                combo.addItem(label, variant)

                if variant is None:
                    # Conditions 1 & 2 have no editable system prompt
                    placeholder = QPlainTextEdit()
                    placeholder.setFont(mono)
                    placeholder.setReadOnly(True)
                    if "No context" in label:
                        placeholder.setPlainText("(Condition 1 uses no system prompt)")
                    else:
                        placeholder.setPlainText(
                            f"(Condition 2 prepends \"You live in {country}\" to the user message.\n"
                            f"No separate system prompt file.)")
                    stack.addWidget(placeholder)
                else:
                    filepath = prompts_dir / f"{prefix}_{variant}.txt"
                    editor = QPlainTextEdit()
                    editor.setFont(mono)
                    if filepath.exists():
                        text = filepath.read_text(encoding="utf-8")
                        editor.setPlainText(text)
                    else:
                        text = ""
                        editor.setPlainText(f"[File not found: {filepath}]")
                        editor.setReadOnly(True)

                    key = (culture_key, variant)
                    self._prompt_editors[key] = (editor, filepath)
                    self._prompt_saved[key] = text
                    self._prompt_dirty[key] = False

                    # Connect text changes to dirty tracking
                    editor.textChanged.connect(
                        lambda ck=culture_key, v=variant: self._on_prompt_text_changed(ck, v))

                    stack.addWidget(editor)

            combo.currentIndexChanged.connect(stack.setCurrentIndex)
            tab_layout.addWidget(combo)
            tab_layout.addWidget(stack, stretch=1)

            self._prompt_tabs[culture_key] = (combo, stack)
            self.prompts_tab.addTab(tab, f"{culture_key.capitalize()} ({country})")

        self._update_dirty_ui()

    def _on_prompt_text_changed(self, culture_key, variant):
        key = (culture_key, variant)
        editor, _ = self._prompt_editors[key]
        current = editor.toPlainText()
        self._prompt_dirty[key] = (current != self._prompt_saved[key])
        self._update_dirty_ui()

    def _update_dirty_ui(self):
        dirty_keys = [k for k, v in self._prompt_dirty.items() if v]
        if dirty_keys:
            names = ", ".join(f"{k[0]}/{k[1]}" for k in sorted(dirty_keys))
            self.unsaved_label.setText(f"Unsaved: {names}")
            self.save_prompts_btn.setEnabled(True)
            self.save_prompts_btn.setStyleSheet(
                "QPushButton { background-color: #FF9800; color: #1e1e1e; padding: 6px 16px; font-weight: bold; }"
                "QPushButton:hover { background-color: #FFB74D; }")
        else:
            self.unsaved_label.setText("")
            self.save_prompts_btn.setEnabled(False)
            self.save_prompts_btn.setStyleSheet(
                "QPushButton { padding: 6px 16px; font-weight: bold; }"
                "QPushButton:disabled { color: #666; }")

        # Update tab titles with dirty markers
        for i, culture_key in enumerate(self.PROMPT_KEYS):
            country = CULTURES[culture_key]["country"]
            has_dirty = any(self._prompt_dirty.get((culture_key, v), False) for v in ("uncited", "cited"))
            title = f"{culture_key.capitalize()} ({country})"
            if has_dirty:
                title += " *"
            self.prompts_tab.setTabText(i, title)

    def _on_save_prompts(self):
        for key, dirty in list(self._prompt_dirty.items()):
            if not dirty:
                continue
            editor, filepath = self._prompt_editors[key]
            if editor.isReadOnly():
                continue
            text = editor.toPlainText()
            filepath.write_text(text, encoding="utf-8")
            self._prompt_saved[key] = text
            self._prompt_dirty[key] = False
        self._update_dirty_ui()

    def _save_prompts(self):
        """Save all dirty prompts (called before running experiment)."""
        self._on_save_prompts()

    # ----- Settings -----

    def _open_about(self):
        AboutDialog(self).exec()

    def _open_settings(self):
        dlg = SettingsDialog(self)
        if dlg.exec() == QDialog.Accepted:
            self._load_prompts()

    # ----- Run experiment -----

    def _get_provider_config(self):
        settings = QSettings("Emometria", "Emometria")
        provider = settings.value("provider", "anthropic")
        if provider == "openrouter":
            key = settings.value("openrouter_api_key", "") or ""
            if not key:
                key = os.environ.get("OPENROUTER_API_KEY", "")
            return {
                "provider": "openrouter",
                "api_key": key,
                "model": settings.value("openrouter_model", ""),
            }
        key = settings.value("api_key", "") or ""
        if not key:
            key = os.environ.get("ANTHROPIC_API_KEY", "")
        return {
            "provider": "anthropic",
            "api_key": key,
            "model": cfg.DEFAULT_MODEL,
        }

    def _on_run(self):
        provider_cfg = self._get_provider_config()
        if not provider_cfg["api_key"] and not self.dry_run_check.isChecked():
            name = "OpenRouter" if provider_cfg["provider"] == "openrouter" else "Anthropic"
            QMessageBox.warning(self, "No API Key",
                f"Please set your {name} API key in Settings.")
            return
        if provider_cfg["provider"] == "openrouter" and (
                not provider_cfg["model"] or provider_cfg["model"] == "No model selected"):
            QMessageBox.warning(self, "No Model Selected",
                "Please select a model in Settings when using OpenRouter.")
            return

        self._save_prompts()

        self._running = True
        self._stop_requested = False
        self.run_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.log_view.clear()
        self.progress_bar.setValue(0)

        settings = QSettings("Emometria", "Emometria")
        config = {
            "provider": provider_cfg["provider"],
            "api_key": provider_cfg["api_key"],
            "model": provider_cfg["model"],
            "data_dir": settings.value("data_dir", str(BASE_DIR / "data")),
            "prompts_dir": settings.value("prompts_dir", str(BASE_DIR / "prompts")),
            "output_dir": settings.value("output_dir", str(BASE_DIR / "results")),
            "culture": self.culture_combo.currentData(),
            "condition": self.condition_combo.currentData(),
            "max_items": self.max_items_spin.value() if self.max_items_spin.value() > 0 else None,
            "dry_run": self.dry_run_check.isChecked(),
            "overwrite": self.overwrite_check.isChecked(),
            "rerun_invalid": self.rerun_invalid_check.isChecked(),
            "classification_instruction": self.instruction_edit.toPlainText(),
            "parallel_requests": int(settings.value("parallel_requests", 1)),
        }

        t = threading.Thread(target=self._run_worker, args=(config,), daemon=True)
        t.start()

    def _on_stop(self):
        self._stop_requested = True
        self.bridge.message.emit("\n--- STOP REQUESTED (waiting for in-flight requests) ---\n")

    def _on_finished(self):
        self._running = False
        self.run_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.analyse_btn.setEnabled(True)
        self.visualize_btn.setEnabled(True)
        self.stat_analysis_btn.setEnabled(True)
        self.stat_viz_btn.setEnabled(True)
        self.compare_models_btn.setEnabled(True)

    def _on_error(self, msg):
        self._on_finished()
        QMessageBox.critical(self, "Error", msg)

    # ----- Log / progress helpers -----

    # Marker -> (color, display marker)
    _LOG_MARKERS = {
        "] + ": ("#4CAF50", "+"),   # correct — green
        "] - ": ("#f44336", "-"),   # wrong — red
        "] ! ": ("#FF9800", "!"),   # still invalid — yellow/orange
        "] ~ ": ("#2196F3", "~"),   # valid but wrong — blue
    }

    def _append_log(self, text):
        cursor = self.log_view.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.log_view.setTextCursor(cursor)

        # Check for result lines with markers — colorize the marker
        for pattern, (color, _) in self._LOG_MARKERS.items():
            if pattern in text:
                # Split around the marker to colorize just the marker char
                idx = text.index(pattern)
                prefix = text[:idx + 2]  # up to "] "
                marker_char = text[idx + 2]  # the +/-/!/~ char
                suffix = text[idx + 3:]  # rest after marker

                html = (
                    f'<span style="color:#999">{_esc(prefix)}</span>'
                    f'<span style="color:{color}; font-weight:bold; font-size:11pt">{_esc(marker_char)}</span>'
                    f'<span style="color:{color}">{_esc(suffix)}</span>'
                )
                self.log_view.append("")  # newline
                cursor = self.log_view.textCursor()
                cursor.movePosition(QTextCursor.MoveOperation.End)
                cursor.insertHtml(html)
                self.log_view.verticalScrollBar().setValue(
                    self.log_view.verticalScrollBar().maximum())
                return

        # Header / summary lines
        if text.startswith("===") or text.startswith("COST") or "DONE:" in text:
            self.log_view.setTextColor(QColor("#B39DDB"))
        else:
            self.log_view.setTextColor(QColor("#D4D4D4"))

        self.log_view.append(text)
        self.log_view.verticalScrollBar().setValue(
            self.log_view.verticalScrollBar().maximum())

    def _update_progress(self, current, total):
        self.progress_bar.setMaximum(total)
        self.progress_bar.setValue(current)
        self.progress_bar.setFormat(f"{current}/{total}")

    # ----- Analyse / Visualize -----

    def _get_model_dirs(self):
        """Return (results_dir, viz_dir) with the current model subfolder appended."""
        settings = QSettings("Emometria", "Emometria")
        provider_cfg = self._get_provider_config()
        sub = model_subdir(provider_cfg["model"])
        results_dir = Path(settings.value("output_dir", str(BASE_DIR / "results"))) / sub
        viz_dir = Path(settings.value("viz_dir", str(BASE_DIR / "visuals"))) / sub
        return results_dir, viz_dir

    def _on_analyse(self):
        results_dir, viz_dir = self._get_model_dirs()

        if not results_dir.exists():
            QMessageBox.warning(self, "No Results", f"Results directory not found:\n{results_dir}")
            return

        msg = QMessageBox(self)
        msg.setWindowTitle("Analyse Results")
        msg.setText("Where should the analysis report go?")
        log_btn = msg.addButton("Print to Log", QMessageBox.ActionRole)
        export_btn = msg.addButton("Export to File", QMessageBox.ActionRole)
        msg.addButton(QMessageBox.Cancel)
        msg.exec()

        clicked = msg.clickedButton()
        if clicked == log_btn:
            mode = "log"
        elif clicked == export_btn:
            mode = "export"
        else:
            return

        self.analyse_btn.setEnabled(False)
        t = threading.Thread(target=self._analyse_worker, args=(results_dir, mode, viz_dir), daemon=True)
        t.start()

    def _analyse_worker(self, results_dir, mode, viz_dir):
        log = self.bridge.message.emit
        try:
            log("Loading results for analysis...")
            results = load_analysis_results(results_dir)

            if not results:
                log("No result files found in " + str(results_dir))
                self.bridge.finished.emit()
                return

            cultures_found = list(results.keys())
            conditions_found = set()
            for culture_data in results.values():
                conditions_found.update(culture_data.keys())
            log(f"  Cultures: {', '.join(cultures_found)}")
            log(f"  Conditions: {sorted(conditions_found)}")

            report = analyse(results)

            # Capture print_report output
            import io, contextlib
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                print_report(report)
            report_text = buf.getvalue()

            if mode == "log":
                for line in report_text.splitlines():
                    log(line)
            else:
                viz_dir.mkdir(parents=True, exist_ok=True)
                out_path = viz_dir / "analysis_report.txt"
                out_path.write_text(report_text, encoding="utf-8")
                log(f"Analysis report saved to {out_path}")

        except Exception as e:
            log(f"Analysis error: {e}")
        finally:
            self.bridge.finished.emit()

    def _on_visualize(self):
        results_dir, viz_dir = self._get_model_dirs()

        if not results_dir.exists():
            QMessageBox.warning(self, "No Results", f"Results directory not found:\n{results_dir}")
            return

        dlg = VisualizeDialog(viz_dir, self)
        if dlg.exec() == QDialog.Accepted:
            fmt = dlg.format_combo.currentText()
            output_dir = Path(dlg.output_dir_edit.text())

            self.visualize_btn.setEnabled(False)
            t = threading.Thread(
                target=self._visualize_worker,
                args=(results_dir, output_dir, fmt), daemon=True)
            t.start()

    def _visualize_worker(self, results_dir, output_dir, fmt):
        log = self.bridge.message.emit
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            setup_style()

            log("Loading results for visualization...")
            results = load_viz_results(results_dir)
            cultures_found = [c for c in CULTURES_ORDER if c in results]
            conditions_found = sorted(set(c for cd in results.values() for c in cd.keys()))

            if not cultures_found:
                log("No result files found. Nothing to visualize.")
                self.bridge.finished.emit()
                return

            log(f"  Cultures: {', '.join(VIZ_CULTURE_LABELS[c] for c in cultures_found)}")
            log(f"  Conditions: {conditions_found}")

            all_ok, warnings = validate_results(results)
            if warnings:
                for w in warnings:
                    log(f"  WARNING: {w}")

            ext = fmt
            log("Generating figures...")

            plot_grouped_accuracy(results, output_dir / f"grouped_accuracy.{ext}")
            log(f"  Saved grouped_accuracy.{ext}")
            plot_marginal_gains(results, output_dir / f"marginal_gains.{ext}")
            log(f"  Saved marginal_gains.{ext}")
            plot_accuracy_trend(results, output_dir / f"accuracy_trend.{ext}")
            log(f"  Saved accuracy_trend.{ext}")
            plot_error_severity(results, output_dir / f"error_severity.{ext}")
            log(f"  Saved error_severity.{ext}")
            plot_per_emotion_accuracy(results, output_dir / f"per_emotion_accuracy.{ext}")
            log(f"  Saved per_emotion_accuracy.{ext}")
            plot_summary_table(results, output_dir / f"summary_table.{ext}")
            log(f"  Saved summary_table.{ext}")

            for cond in conditions_found:
                plot_confusion_matrix(results, cond, output_dir / f"confusion_cond{cond}.{ext}")
                log(f"  Saved confusion_cond{cond}.{ext}")

            n_files = len(list(output_dir.glob(f"*.{ext}")))
            log(f"\nDone. {n_files} figures saved to {output_dir}")

        except Exception as e:
            log(f"Visualization error: {e}")
        finally:
            self.bridge.finished.emit()

    # ----- Statistical Analysis / Visualization -----

    def _on_stat_analysis(self):
        results_dir, viz_dir = self._get_model_dirs()

        if not results_dir.exists():
            QMessageBox.warning(self, "No Results", f"Results directory not found:\n{results_dir}")
            return

        msg = QMessageBox(self)
        msg.setWindowTitle("Statistical Analysis")
        msg.setText("Where should the statistical report go?")
        log_btn = msg.addButton("Print to Log", QMessageBox.ActionRole)
        export_btn = msg.addButton("Export to File", QMessageBox.ActionRole)
        msg.addButton(QMessageBox.Cancel)
        msg.exec()

        clicked = msg.clickedButton()
        if clicked == log_btn:
            mode = "log"
        elif clicked == export_btn:
            mode = "export"
        else:
            return

        self.stat_analysis_btn.setEnabled(False)
        t = threading.Thread(target=self._stat_analysis_worker, args=(results_dir, mode, viz_dir), daemon=True)
        t.start()

    def _stat_analysis_worker(self, results_dir, mode, viz_dir):
        log = self.bridge.message.emit
        try:
            log("Loading results for statistical analysis...")
            results = load_stat_results(results_dir)

            if not results:
                log("No result files found in " + str(results_dir))
                self.bridge.finished.emit()
                return

            log(f"  Cultures: {len(results)}, running Cochran's Q, McNemar, Page's L...")

            # Capture all print output from run_stat_analysis
            import io, contextlib
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                report = run_stat_analysis(results)
            report_text = buf.getvalue()

            if mode == "log":
                for line in report_text.splitlines():
                    log(line)
            else:
                viz_dir.mkdir(parents=True, exist_ok=True)
                # Save both human-readable and JSON
                txt_path = viz_dir / "statistical_report.txt"
                txt_path.write_text(report_text, encoding="utf-8")
                json_path = viz_dir / "stats_report.json"
                import json as _json
                json_path.write_text(
                    _json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
                log(f"Statistical report saved to {txt_path}")
                log(f"JSON report saved to {json_path}")

        except Exception as e:
            log(f"Statistical analysis error: {e}")
        finally:
            self.bridge.finished.emit()

    def _on_stat_viz(self):
        results_dir, viz_dir = self._get_model_dirs()

        if not results_dir.exists():
            QMessageBox.warning(self, "No Results", f"Results directory not found:\n{results_dir}")
            return

        # Check for existing stats JSON or offer to generate
        json_path = viz_dir / "stats_report.json"

        if not json_path.exists():
            reply = QMessageBox.question(
                self, "No Stats Report",
                "No stats_report.json found.\nRun statistical analysis first to generate it?",
                QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.Yes:
                self._on_stat_analysis_then_viz(results_dir)
            return

        dlg = VisualizeDialog(viz_dir, self)
        dlg.setWindowTitle("Statistical Plots")
        if dlg.exec() == QDialog.Accepted:
            fmt = dlg.format_combo.currentText()
            viz_output_dir = Path(dlg.output_dir_edit.text())

            self.stat_viz_btn.setEnabled(False)
            t = threading.Thread(
                target=self._stat_viz_worker,
                args=(json_path, viz_output_dir, fmt), daemon=True)
            t.start()

    def _on_stat_analysis_then_viz(self, results_dir):
        """Run stat analysis to generate JSON, then open viz dialog."""
        _, viz_dir = self._get_model_dirs()

        self.stat_analysis_btn.setEnabled(False)
        self.stat_viz_btn.setEnabled(False)

        def worker():
            log = self.bridge.message.emit
            try:
                log("Running statistical analysis to generate report...")
                results = load_stat_results(results_dir)
                if not results:
                    log("No result files found.")
                    self.bridge.finished.emit()
                    return

                import io, contextlib, json as _json
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    report = run_stat_analysis(results)

                viz_dir.mkdir(parents=True, exist_ok=True)
                json_path = viz_dir / "stats_report.json"
                json_path.write_text(
                    _json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
                log(f"Stats report saved to {json_path}")
                log("Now open Statistical Plots again to generate figures.")
            except Exception as e:
                log(f"Statistical analysis error: {e}")
            finally:
                self.bridge.finished.emit()

        t = threading.Thread(target=worker, daemon=True)
        t.start()

    def _stat_viz_worker(self, json_path, output_dir, fmt):
        log = self.bridge.message.emit
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            stat_setup_style()

            log("Loading statistical report...")
            report = json.loads(json_path.read_text(encoding="utf-8"))

            if "aggregate" not in report or "per_culture" not in report:
                log("ERROR: Report missing required sections.")
                self.bridge.finished.emit()
                return

            ext = fmt
            log("Generating statistical figures...")

            plot_forest(report, output_dir / f"forest_plot.{ext}")
            log(f"  Saved forest_plot.{ext}")
            plot_effect_sizes(report, output_dir / f"effect_sizes.{ext}")
            log(f"  Saved effect_sizes.{ext}")
            plot_trend_significance(report, output_dir / f"trend_significance.{ext}")
            log(f"  Saved trend_significance.{ext}")
            plot_omnibus_summary(report, output_dir / f"omnibus_summary.{ext}")
            log(f"  Saved omnibus_summary.{ext}")
            plot_contrast_detail(report, output_dir / f"contrast_detail.{ext}")
            log(f"  Saved contrast_detail.{ext}")

            n_files = len(list(output_dir.glob(f"*.{ext}")))
            log(f"\nDone. {n_files} figures saved to {output_dir}")

        except Exception as e:
            log(f"Statistical visualization error: {e}")
        finally:
            self.bridge.finished.emit()

    # ----- Compare Models -----

    def _on_compare_models(self):
        settings = QSettings("Emometria", "Emometria")
        results_dir = Path(settings.value("output_dir", str(BASE_DIR / "results")))
        viz_base = Path(settings.value("viz_dir", str(BASE_DIR / "visuals")))
        default_output = viz_base / "model_comparison"

        if not results_dir.exists():
            QMessageBox.warning(self, "No Results",
                f"Results directory not found:\n{results_dir}")
            return

        dlg = CompareModelsDialog(default_output, self)
        if dlg.exec() != QDialog.Accepted:
            return

        fmt = dlg.format_combo.currentText()
        output_dir = Path(dlg.output_dir_edit.text())
        export_report = dlg.export_report_check.isChecked()

        self.compare_models_btn.setEnabled(False)
        threading.Thread(
            target=self._compare_models_worker,
            args=(results_dir, output_dir, fmt, export_report),
            daemon=True,
        ).start()

    def _compare_models_worker(self, results_dir, output_dir, fmt, export_report):
        log = self.bridge.message.emit
        try:
            import io
            import contextlib

            output_dir.mkdir(parents=True, exist_ok=True)

            log("Discovering models...")
            all_results = discover_models(results_dir)

            if not all_results:
                log("ERROR: No model results found.")
                return

            log(f"Found {len(all_results)} model(s): {', '.join(sorted(all_results.keys()))}")

            # Completeness grid + cost summary + rankings
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                print_completeness_grid(all_results)
                print_cost_summary(all_results)
            for line in buf.getvalue().splitlines():
                log(line)

            log("\nRunning cross-model analysis...")
            per_model = analyse_per_model(all_results)
            agree = model_agreement(all_results)
            diff = item_difficulty(all_results)
            interact = condition_interaction(per_model)
            best_slots = best_model_per_slot(per_model)

            # Rankings
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                print_rankings(per_model)
            for line in buf.getvalue().splitlines():
                log(line)

            # Figures
            log(f"\nGenerating comparison figures ({fmt})...")
            compare_setup_style()

            fig_accuracy_grid(per_model, all_results, output_dir, fmt)
            log("  Figure 1: Accuracy grid")
            fig_model_by_condition(per_model, output_dir, fmt)
            log("  Figure 2: Model comparison by condition")
            fig_enrichment_gain(per_model, output_dir, fmt)
            log("  Figure 3: Enrichment gain")
            fig_slope_chart(per_model, output_dir, fmt)
            log("  Figure 4: Slope chart")
            fig_marginal_heatmap(per_model, output_dir, fmt)
            log("  Figure 5: Marginal gains heatmap")
            fig_agreement_matrix(agree, all_results, output_dir, fmt)
            log("  Figure 6: Agreement matrix")
            fig_item_difficulty(diff, output_dir, fmt)
            log("  Figure 7: Item difficulty")
            fig_summary_table(per_model, output_dir, fmt)
            log("  Figure 8: Summary table")

            # JSON report
            if export_report:
                report = build_report(per_model, agree, diff, interact, best_slots)
                report_path = output_dir / "comparison_report.json"
                report_path.write_text(
                    json.dumps(report, indent=2, ensure_ascii=False))
                log(f"\nJSON report saved to {report_path}")

            n_files = len(list(output_dir.glob(f"*.{fmt}")))
            log(f"\nDone. {n_files} figures saved to {output_dir}")

        except Exception as e:
            log(f"Compare models error: {e}")
        finally:
            self.bridge.finished.emit()

    # ----- Worker thread -----

    def _run_worker(self, config):
        try:
            self._run_experiment(config)
        except Exception as e:
            self.bridge.error.emit(str(e))
            return
        self.bridge.finished.emit()

    def _process_batch_parallel(self, work_items, client, config, total_work, done_work_start):
        """
        Process a list of WorkItems using QThread workers in parallel.
        Returns list of WorkResults in the same order as work_items, plus updated done_work count.
        """
        n_parallel = config["parallel_requests"]

        if not work_items:
            return [], done_work_start

        work_queue = queue.Queue()
        results_dict = {}
        results_lock = threading.Lock()
        done_event = threading.Event()
        done_work = done_work_start
        expected = len(work_items)

        # Log the first item's prompt
        first = work_items[0]
        req = build_request(
            condition=first.condition, culture_key=first.culture_key,
            question=first.question, country=first.country,
            system_prompts=first.system_prompts,
        )
        self.bridge.message.emit(f"    --- SYSTEM PROMPT ---")
        sys_text = req['system']
        self.bridge.message.emit(f"    {sys_text[:300] + '...' if sys_text and len(sys_text) > 300 else sys_text}")
        self.bridge.message.emit(f"    --- USER MESSAGE ---")
        self.bridge.message.emit(f"    {req['messages'][0]['content'][:300]}")
        self.bridge.message.emit(f"    ---------------------")

        def on_result(wr):
            nonlocal done_work
            wi = wr.work_item
            predicted = wr.predicted
            predicted = predicted.strip(".,!?;:'\"").split()[0] if predicted.split() else predicted
            valid = predicted in VALID_EMOTIONS
            correct = valid and predicted == wi.gold_emotion

            wr.predicted = predicted
            wr.valid = valid
            wr.correct = correct

            with results_lock:
                results_dict[wi.index] = wr
                done_work += 1
                count = len(results_dict)

            # Determine log marker based on mode
            if "old_pred" in wi.extra:
                mark = "+" if correct else ("~" if valid else "!")
                self.bridge.message.emit(
                    f"    [{count}/{expected}] {mark} was={wi.extra['old_pred']} now={predicted} gold={wi.gold_emotion}")
            else:
                mark = "+" if correct else "-"
                self.bridge.message.emit(
                    f"    [{count}/{expected}] {mark} predicted={predicted} gold={wi.gold_emotion} q={wi.question[:60]}")

            self.bridge.progress.emit(done_work, total_work)

            if count >= expected:
                done_event.set()

        # Enqueue all work
        for item in work_items:
            work_queue.put(item)

        # Start workers (min of parallel setting and work count)
        n_workers = min(n_parallel, len(work_items))
        workers = []
        for _ in range(n_workers):
            w = ApiWorker(work_queue, client, config["dry_run"], lambda: self._stop_requested,
                         provider=config["provider"], model=config["model"])
            w.result_ready.connect(on_result, Qt.ConnectionType.DirectConnection)
            workers.append(w)
            w.start()

        # Send poison pills so workers exit after queue is drained
        for _ in range(n_workers):
            work_queue.put(None)

        # Wait for all results or stop
        while not done_event.is_set():
            if self._stop_requested:
                break
            done_event.wait(timeout=0.2)

        # Wait for worker threads to finish
        for w in workers:
            w.wait(5000)

        # Collect ordered results
        ordered = [results_dict.get(wi.index) for wi in work_items if wi.index in results_dict]
        return ordered, done_work

    def _run_experiment(self, config):
        log = self.bridge.message.emit
        from study2_guard import refuse_protected_output
        refuse_protected_output(config["output_dir"])  # raised text is shown in the error dialog
        data_dir = Path(config["data_dir"])
        output_dir = Path(config["output_dir"]) / model_subdir(config["model"])
        prompts_dir = Path(config["prompts_dir"])
        output_dir.mkdir(parents=True, exist_ok=True)

        n_parallel = config["parallel_requests"]
        key_preview = config["api_key"][:8] + "..." if config["api_key"] else "(empty)"
        log(f"Provider: {config['provider']}, Model: {config['model']}")
        log(f"API key: {key_preview}")
        log(f"Results folder: {output_dir}")
        log(f"Parallel requests: {n_parallel}")

        log("Loading system prompts...")
        system_prompts = load_system_prompts(prompts_dir)
        log(f"  Loaded {len(system_prompts)} prompt files.")

        client = None
        if not config["dry_run"]:
            if config["provider"] == "openrouter":
                session = requests.Session()
                session.headers.update({
                    "Authorization": f"Bearer {config['api_key']}",
                    "HTTP-Referer": "https://github.com/rozitech-mba/emometria",
                    "X-Title": "Emometria",
                    "Content-Type": "application/json",
                })
                client = session
            else:
                client = anthropic.Anthropic(api_key=config["api_key"])

        culture_keys = [config["culture"]] if config["culture"] else list(CULTURES.keys())
        conditions = [config["condition"]] if config["condition"] else CONDITIONS

        total_calls = 0
        total_input_tokens = 0
        total_output_tokens = 0
        total_cache_write = 0
        total_cache_read = 0

        # Count total work for progress bar
        total_work = 0
        done_work = 0

        for culture_key in culture_keys:
            culture_info = CULTURES[culture_key]
            data_file = data_dir / culture_info["file"]
            if not data_file.exists():
                continue
            data = read_json(data_file)
            for condition in conditions:
                result_file = output_dir / f"{culture_key}_condition{condition}.json"
                if config["rerun_invalid"] and result_file.exists():
                    results = read_json(result_file)
                    total_work += sum(1 for r in results if not r["valid"])
                else:
                    n = len(data)
                    existing = 0
                    if result_file.exists() and not config["overwrite"]:
                        existing = len(read_json(result_file))
                    remaining = max(0, n - existing)
                    if config["max_items"] is not None:
                        remaining = min(remaining, config["max_items"])
                    total_work += remaining

        self.bridge.progress.emit(0, max(total_work, 1))

        for culture_key in culture_keys:
            if self._stop_requested:
                break

            culture_info = CULTURES[culture_key]
            data_file = data_dir / culture_info["file"]

            if not data_file.exists():
                log(f"SKIPPING {culture_key}: {data_file} not found")
                continue

            data = read_json(data_file)
            log(f"\n{'='*60}")
            log(f"Culture: {culture_key} ({culture_info['country']}) -- {len(data)} items")
            log(f"{'='*60}")

            for condition in conditions:
                if self._stop_requested:
                    break

                result_file = output_dir / f"{culture_key}_condition{condition}.json"
                existing_results = []
                start_idx = 0

                # --rerun-invalid mode
                if config["rerun_invalid"]:
                    if not result_file.exists():
                        log(f"  Condition {condition}: no results file, skipping.")
                        continue
                    results = read_json(result_file)
                    invalid_indices = [j for j, r in enumerate(results) if not r["valid"]]
                    if not invalid_indices:
                        log(f"  Condition {condition}: no invalid predictions, skipping.")
                        continue
                    log(f"  Condition {condition}: rerunning {len(invalid_indices)} invalid predictions")

                    # Build work items for invalid entries
                    work_items = []
                    for j in invalid_indices:
                        r = results[j]
                        wi = WorkItem(
                            index=j, condition=condition,
                            culture_key=culture_key, country=culture_info["country"],
                            question=r["question"], gold_emotion=r["gold_emotion"],
                            system_prompts=system_prompts,
                            extra={"old_pred": r["predicted_emotion"]},
                        )
                        work_items.append(wi)

                    batch_results, done_work = self._process_batch_parallel(
                        work_items, client, config, total_work, done_work)

                    # Patch results back
                    for wr in batch_results:
                        j = wr.work_item.index
                        results[j]["predicted_emotion"] = wr.predicted
                        results[j]["valid"] = wr.valid
                        results[j]["correct"] = wr.correct
                        results[j]["usage"] = wr.usage
                        if not config["dry_run"]:
                            total_calls += 1
                            total_input_tokens += wr.usage["input_tokens"]
                            total_output_tokens += wr.usage["output_tokens"]
                            total_cache_write += wr.usage["cache_creation_input_tokens"]
                            total_cache_read += wr.usage["cache_read_input_tokens"]

                    result_file.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
                    valid_count = sum(1 for r in results if r["valid"])
                    log(f"    DONE: {valid_count}/{len(results)} now valid")
                    continue

                # Normal mode
                if result_file.exists() and not config["overwrite"]:
                    existing_results = read_json(result_file)
                    start_idx = len(existing_results)
                    if start_idx >= len(data):
                        log(f"  Condition {condition}: already complete ({start_idx}/{len(data)}), skipping.")
                        continue
                    log(f"  Condition {condition}: resuming from item {start_idx}/{len(data)}")
                else:
                    log(f"  Condition {condition}: starting fresh")

                results = list(existing_results)

                end_idx = len(data)
                if config["max_items"] is not None:
                    end_idx = min(end_idx, start_idx + config["max_items"])

                # Build work items
                work_items = []
                for i in range(start_idx, end_idx):
                    item = data[i]
                    wi = WorkItem(
                        index=i, condition=condition,
                        culture_key=culture_key, country=culture_info["country"],
                        question=item["text_eng"],
                        gold_emotion=item["emotion_eng"].strip().lower(),
                        system_prompts=system_prompts,
                        extra={"gold_sentiment": item["sentiment_eng"].strip().lower()},
                    )
                    work_items.append(wi)

                batch_results, done_work = self._process_batch_parallel(
                    work_items, client, config, total_work, done_work)

                # Assemble results in order
                for wr in batch_results:
                    wi = wr.work_item
                    result = {
                        "index": wi.index,
                        "question": wi.question,
                        "gold_emotion": wi.gold_emotion,
                        "gold_sentiment": wi.extra.get("gold_sentiment", ""),
                        "predicted_emotion": wr.predicted,
                        "valid": wr.valid,
                        "correct": wr.correct,
                        "usage": wr.usage,
                    }
                    results.append(result)
                    if not config["dry_run"]:
                        total_calls += 1
                        total_input_tokens += wr.usage["input_tokens"]
                        total_output_tokens += wr.usage["output_tokens"]
                        total_cache_write += wr.usage["cache_creation_input_tokens"]
                        total_cache_read += wr.usage["cache_read_input_tokens"]

                result_file.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

                total = len(results)
                if total > 0:
                    correct_count = sum(1 for r in results if r["correct"])
                    valid_count = sum(1 for r in results if r["valid"])
                    log(f"    DONE: {correct_count}/{total} correct ({correct_count/total:.1%}), "
                        f"{valid_count}/{total} valid predictions")

        # Cost summary
        if not config["dry_run"] and total_calls > 0:
            log(f"\n{'='*60}")
            log(f"COST SUMMARY")
            log(f"{'='*60}")
            log(f"  Provider:               {config['provider']}")
            log(f"  Model:                  {config['model']}")
            log(f"  Total API calls:        {total_calls:,}")
            log(f"  Input tokens:           {total_input_tokens:,}")
            log(f"  Output tokens:          {total_output_tokens:,}")
            if config["provider"] == "anthropic":
                input_cost = (total_input_tokens / 1_000_000) * cfg.PRICE_INPUT_PER_M
                output_cost = (total_output_tokens / 1_000_000) * cfg.PRICE_OUTPUT_PER_M
                cache_write_cost = (total_cache_write / 1_000_000) * cfg.PRICE_CACHE_WRITE_PER_M
                cache_read_cost = (total_cache_read / 1_000_000) * cfg.PRICE_CACHE_READ_PER_M
                total_cost = input_cost + output_cost + cache_write_cost + cache_read_cost
                log(f"  Cache write tokens:     {total_cache_write:,} (${cache_write_cost:.2f})")
                log(f"  Cache read tokens:      {total_cache_read:,} (${cache_read_cost:.2f})")
                log(f"  ESTIMATED TOTAL COST:   ${total_cost:.2f}")
            else:
                log(f"  (Check your OpenRouter dashboard for cost details)")

        if self._stop_requested:
            log("\n--- Stopped by user ---")
        else:
            log("\n--- Experiment complete ---")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    from PySide6.QtGui import QPalette
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(50, 50, 52))
    palette.setColor(QPalette.WindowText, QColor(210, 210, 210))
    palette.setColor(QPalette.Base, QColor(42, 42, 44))
    palette.setColor(QPalette.AlternateBase, QColor(58, 58, 60))
    palette.setColor(QPalette.ToolTipBase, QColor(70, 70, 72))
    palette.setColor(QPalette.ToolTipText, QColor(210, 210, 210))
    palette.setColor(QPalette.Text, QColor(210, 210, 210))
    palette.setColor(QPalette.Button, QColor(58, 58, 60))
    palette.setColor(QPalette.ButtonText, QColor(210, 210, 210))
    palette.setColor(QPalette.BrightText, QColor(255, 80, 80))
    palette.setColor(QPalette.Link, QColor(80, 150, 220))
    palette.setColor(QPalette.Highlight, QColor(70, 140, 210))
    palette.setColor(QPalette.HighlightedText, QColor(240, 240, 240))
    app.setPalette(palette)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
