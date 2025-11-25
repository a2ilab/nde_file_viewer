"""
NDE File Viewer - Main Application Window.

VS Code-style HDF5/NDE file viewer with tree explorer and data visualization.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Dict, List, Optional

import h5py
import numpy as np
import qtawesome as qta
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QAction, QKeySequence, QFont, QColor, QIcon
from PySide6.QtWidgets import (
    QMainWindow, QSplitter, QTreeWidget, QTreeWidgetItem,
    QTableWidget, QTableWidgetItem, QFileDialog, QMessageBox,
    QStatusBar, QToolBar, QHeaderView, QWidget, QVBoxLayout,
    QHBoxLayout, QLineEdit, QLabel, QTabWidget, QTextEdit,
    QPushButton, QMenu, QApplication, QToolButton
)

from .core import HDF5Handler
from .widgets import PlotCanvas
from .styles import VSCodeDarkTheme


class MainWindow(QMainWindow):
    """Main application window with VS Code-style interface."""

    MAX_RECENT_FILES = 10
    SETTINGS_FILE = "settings.json"
    APP_DIR = ".nde_viewer"

    def __init__(self) -> None:
        super().__init__()

        # State
        self._handler = HDF5Handler()
        self._current_dataset: Optional[h5py.Dataset] = None
        self._tree_items: List[QTreeWidgetItem] = []
        self._recent_files: List[str] = []
        self._search_results: List[QTreeWidgetItem] = []
        self._search_index = -1
        self._sidebar_width = 280

        # Initialize
        self._load_settings()
        self._setup_icons()
        self._setup_ui()
        self._setup_menu()
        self._setup_toolbar()
        self._setup_statusbar()
        self._apply_style()

    # =========================================================================
    # Setup Methods
    # =========================================================================

    def _setup_icons(self) -> None:
        """Initialize application icons using qtawesome."""
        color = "#CCCCCC"
        self._icons: Dict[str, QIcon] = {
            "folder": qta.icon("mdi.folder", color="#DCAA00"),
            "folder_open": qta.icon("mdi.folder-open", color="#DCAA00"),
            "dataset": qta.icon("mdi.database", color="#4EC9B0"),
            "file": qta.icon("mdi.file-document-outline", color=color),
            "open": qta.icon("mdi.folder-open-outline", color=color),
            "export": qta.icon("mdi.export", color=color),
            "refresh": qta.icon("mdi.refresh", color=color),
            "close": qta.icon("mdi.close", color=color),
            "chart": qta.icon("mdi.chart-line", color=color),
            "grid": qta.icon("mdi.grid", color=color),
            "image": qta.icon("mdi.image", color=color),
            "info": qta.icon("mdi.information-outline", color=color),
            "list": qta.icon("mdi.format-list-bulleted", color=color),
            "code": qta.icon("mdi.code-braces", color=color),
            "remote": qta.icon("mdi.remote-desktop", color="#16C60C"),
            "sidebar": qta.icon("mdi.page-layout-sidebar-left", color=color),
            "expand": qta.icon("mdi.expand-all", color=color),
            "collapse": qta.icon("mdi.collapse-all", color=color),
        }

    def _setup_ui(self) -> None:
        """Setup main UI components."""
        self.setWindowTitle("NDE File Viewer")
        self.setMinimumSize(1280, 800)

        # Central widget
        central = QWidget()
        self.setCentralWidget(central)

        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Splitter
        self._splitter = QSplitter(Qt.Horizontal)
        layout.addWidget(self._splitter)

        # Sidebar
        self._setup_sidebar()

        # Main panel
        self._setup_main_panel()

        self._splitter.setSizes([280, 1000])
        self._splitter.setStretchFactor(0, 0)
        self._splitter.setStretchFactor(1, 1)

    def _setup_sidebar(self) -> None:
        """Setup sidebar with explorer tree."""
        sidebar = QWidget()
        sidebar.setMinimumWidth(200)
        sidebar.setMaximumWidth(500)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header
        header = QLabel("EXPLORER")
        header.setProperty("heading", True)
        layout.addWidget(header)

        # Search bar
        search_widget = QWidget()
        search_widget.setStyleSheet("background-color: #252526;")
        search_layout = QHBoxLayout(search_widget)
        search_layout.setContentsMargins(8, 4, 8, 8)

        self._search_input = QLineEdit()
        self._search_input.setPlaceholderText("Search...")
        self._search_input.textChanged.connect(self._on_search)
        self._search_input.returnPressed.connect(self._find_next)
        search_layout.addWidget(self._search_input)

        layout.addWidget(search_widget)

        # Tree widget
        self._tree = QTreeWidget()
        self._tree.setHeaderHidden(True)
        self._tree.setIndentation(16)
        self._tree.setAnimated(True)
        self._tree.itemClicked.connect(self._on_item_clicked)
        self._tree.itemExpanded.connect(self._on_item_expanded)
        self._tree.itemCollapsed.connect(self._on_item_collapsed)
        self._tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self._tree.customContextMenuRequested.connect(self._show_context_menu)
        layout.addWidget(self._tree)

        self._splitter.addWidget(sidebar)

    def _setup_main_panel(self) -> None:
        """Setup main panel with tabs."""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self._tabs = QTabWidget()
        self._tabs.setDocumentMode(True)
        layout.addWidget(self._tabs)

        # Properties tab
        self._info_table = QTableWidget()
        self._info_table.setColumnCount(2)
        self._info_table.setHorizontalHeaderLabels(["Property", "Value"])
        self._info_table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeToContents
        )
        self._info_table.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.Stretch
        )
        self._info_table.verticalHeader().setVisible(False)
        self._info_table.setAlternatingRowColors(True)
        self._info_table.setShowGrid(False)
        self._tabs.addTab(self._info_table, self._icons["info"], "Properties")

        # Attributes tab
        self._attr_table = QTableWidget()
        self._attr_table.setColumnCount(3)
        self._attr_table.setHorizontalHeaderLabels(["Name", "Value", "Type"])
        self._attr_table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.Interactive
        )
        self._attr_table.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.Stretch
        )
        self._attr_table.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeToContents
        )
        self._attr_table.verticalHeader().setVisible(False)
        self._attr_table.setAlternatingRowColors(True)
        self._attr_table.setShowGrid(False)
        self._attr_table.setColumnWidth(0, 150)
        self._tabs.addTab(self._attr_table, self._icons["list"], "Attributes")

        # Preview tab
        self._preview = QTextEdit()
        self._preview.setReadOnly(True)
        self._preview.setFont(VSCodeDarkTheme.get_monospace_font())
        self._preview.setLineWrapMode(QTextEdit.NoWrap)
        self._tabs.addTab(self._preview, self._icons["code"], "Preview")

        # Visualization tab
        self._setup_visualization_tab()

        self._splitter.addWidget(panel)

    def _setup_visualization_tab(self) -> None:
        """Setup visualization tab with plot canvas."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        self._plot_canvas = PlotCanvas(widget)
        layout.addWidget(self._plot_canvas)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)

        btn_line = QPushButton("  Line Plot")
        btn_line.setIcon(self._icons["chart"])
        btn_line.clicked.connect(self._plot_1d)

        btn_heatmap = QPushButton("  Heatmap")
        btn_heatmap.setIcon(self._icons["grid"])
        btn_heatmap.setProperty("secondary", True)
        btn_heatmap.clicked.connect(self._plot_2d)

        btn_image = QPushButton("  Image")
        btn_image.setIcon(self._icons["image"])
        btn_image.setProperty("secondary", True)
        btn_image.clicked.connect(self._plot_image)

        btn_layout.addWidget(btn_line)
        btn_layout.addWidget(btn_heatmap)
        btn_layout.addWidget(btn_image)
        btn_layout.addStretch()

        layout.addLayout(btn_layout)
        self._tabs.addTab(widget, self._icons["chart"], "Visualization")

    def _setup_menu(self) -> None:
        """Setup menu bar."""
        menubar = self.menuBar()

        # File menu
        file_menu = menubar.addMenu("&File")

        open_action = QAction(self._icons["open"], "&Open File...", self)
        open_action.setShortcut(QKeySequence.Open)
        open_action.triggered.connect(self._open_file)
        file_menu.addAction(open_action)

        self._recent_menu = QMenu("Open &Recent", self)
        self._recent_menu.setIcon(self._icons["folder"])
        file_menu.addMenu(self._recent_menu)
        self._update_recent_menu()

        file_menu.addSeparator()

        export_menu = QMenu("&Export", self)
        export_menu.setIcon(self._icons["export"])
        export_menu.addAction("Export to CSV...", self._export_csv)
        export_menu.addAction("Export to NumPy...", self._export_npy)
        file_menu.addMenu(export_menu)

        file_menu.addSeparator()

        exit_action = QAction(self._icons["close"], "E&xit", self)
        exit_action.setShortcut(QKeySequence("Alt+F4"))
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # View menu
        view_menu = menubar.addMenu("&View")

        self._sidebar_action = QAction(
            self._icons["sidebar"], "Toggle &Sidebar", self
        )
        self._sidebar_action.setShortcut(QKeySequence("Ctrl+B"))
        self._sidebar_action.setCheckable(True)
        self._sidebar_action.setChecked(True)
        self._sidebar_action.triggered.connect(self._toggle_sidebar)
        view_menu.addAction(self._sidebar_action)

        view_menu.addSeparator()

        expand_action = QAction(self._icons["expand"], "Expand &All", self)
        expand_action.setShortcut(QKeySequence("Ctrl+Shift+E"))
        expand_action.triggered.connect(self._expand_all)
        view_menu.addAction(expand_action)

        collapse_action = QAction(self._icons["collapse"], "&Collapse All", self)
        collapse_action.setShortcut(QKeySequence("Ctrl+Shift+C"))
        collapse_action.triggered.connect(self._collapse_all)
        view_menu.addAction(collapse_action)

        view_menu.addSeparator()

        refresh_action = QAction(self._icons["refresh"], "&Refresh", self)
        refresh_action.setShortcut(QKeySequence("F5"))
        refresh_action.triggered.connect(self._refresh)
        view_menu.addAction(refresh_action)

    def _setup_toolbar(self) -> None:
        """Setup toolbar."""
        toolbar = QToolBar()
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(16, 16))
        self.addToolBar(toolbar)

        # Open button
        open_btn = QToolButton()
        open_btn.setIcon(self._icons["open"])
        open_btn.setToolTip("Open File (Ctrl+O)")
        open_btn.clicked.connect(self._open_file)
        toolbar.addWidget(open_btn)

        # Refresh button
        refresh_btn = QToolButton()
        refresh_btn.setIcon(self._icons["refresh"])
        refresh_btn.setToolTip("Refresh (F5)")
        refresh_btn.clicked.connect(self._refresh)
        toolbar.addWidget(refresh_btn)

        toolbar.addSeparator()

        # Export button
        export_btn = QToolButton()
        export_btn.setIcon(self._icons["export"])
        export_btn.setToolTip("Export Dataset")
        export_btn.setPopupMode(QToolButton.InstantPopup)

        export_menu = QMenu()
        export_menu.addAction("Export to CSV...", self._export_csv)
        export_menu.addAction("Export to NumPy...", self._export_npy)
        export_btn.setMenu(export_menu)
        toolbar.addWidget(export_btn)

    def _setup_statusbar(self) -> None:
        """Setup status bar."""
        self._statusbar = QStatusBar()
        self._statusbar.setSizeGripEnabled(False)
        self.setStatusBar(self._statusbar)

        # Remote indicator
        remote_label = QLabel()
        remote_label.setPixmap(self._icons["remote"].pixmap(14, 14))
        self._statusbar.addWidget(remote_label)

        # File path
        self._file_label = QLabel("No file open")
        self._statusbar.addWidget(self._file_label, 1)

        # Selection info
        self._selection_label = QLabel("")
        self._statusbar.addPermanentWidget(self._selection_label)

        # Encoding
        encoding_label = QLabel("UTF-8")
        self._statusbar.addPermanentWidget(encoding_label)

    def _apply_style(self) -> None:
        """Apply VS Code dark theme."""
        theme = VSCodeDarkTheme()
        QApplication.instance().setStyleSheet(theme.get_stylesheet())

    # =========================================================================
    # Settings
    # =========================================================================

    def _get_settings_path(self) -> Path:
        """Get settings file path."""
        return Path.home() / self.APP_DIR / self.SETTINGS_FILE

    def _load_settings(self) -> None:
        """Load application settings."""
        path = self._get_settings_path()
        if path.exists():
            try:
                with open(path) as f:
                    data = json.load(f)
                    self._recent_files = data.get("recent_files", [])
            except (json.JSONDecodeError, IOError):
                pass

    def _save_settings(self) -> None:
        """Save application settings."""
        path = self._get_settings_path()
        path.parent.mkdir(parents=True, exist_ok=True)

        data = {"recent_files": self._recent_files[:self.MAX_RECENT_FILES]}
        with open(path, "w") as f:
            json.dump(data, f, indent=2)

    def _add_recent_file(self, file_path: str) -> None:
        """Add file to recent files list."""
        if file_path in self._recent_files:
            self._recent_files.remove(file_path)
        self._recent_files.insert(0, file_path)
        self._recent_files = self._recent_files[:self.MAX_RECENT_FILES]
        self._update_recent_menu()
        self._save_settings()

    def _update_recent_menu(self) -> None:
        """Update recent files menu."""
        self._recent_menu.clear()

        for path in self._recent_files:
            if os.path.exists(path):
                action = QAction(
                    self._icons["file"], os.path.basename(path), self
                )
                action.setToolTip(path)
                action.triggered.connect(
                    lambda checked, p=path: self._load_file(p)
                )
                self._recent_menu.addAction(action)

        if not self._recent_files:
            action = QAction("(No recent files)", self)
            action.setEnabled(False)
            self._recent_menu.addAction(action)

    # =========================================================================
    # File Operations
    # =========================================================================

    def _open_file(self) -> None:
        """Open file dialog."""
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Open HDF5/NDE File",
            "",
            "HDF5 Files (*.h5 *.hdf5 *.nde);;All Files (*.*)"
        )
        if path:
            self._load_file(path)

    def _load_file(self, path: str) -> None:
        """Load HDF5/NDE file."""
        try:
            self._close_file()
            self._handler.open(path)
            self._populate_tree()
            self.setWindowTitle(f"{os.path.basename(path)} - NDE File Viewer")
            self._file_label.setText(path)
            self._add_recent_file(path)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to open file:\n{e}")

    def _close_file(self) -> None:
        """Close current file."""
        self._handler.close()
        self._current_dataset = None
        self._tree.clear()
        self._tree_items.clear()
        self._info_table.setRowCount(0)
        self._attr_table.setRowCount(0)
        self._preview.clear()
        self._plot_canvas.clear()
        self._file_label.setText("No file open")
        self._selection_label.setText("")

    def _refresh(self) -> None:
        """Refresh current file."""
        if self._handler.file_path:
            self._load_file(str(self._handler.file_path))

    # =========================================================================
    # Tree Operations
    # =========================================================================

    def _populate_tree(self) -> None:
        """Populate tree with HDF5 structure."""
        self._tree.clear()
        self._tree_items.clear()

        if not self._handler.is_open:
            return

        # Root item
        filename = self._handler.file_path.name
        root = QTreeWidgetItem([filename])
        root.setIcon(0, self._icons["folder_open"])
        root.setData(0, Qt.UserRole, "/")
        root.setData(0, Qt.UserRole + 1, "group")

        self._tree.addTopLevelItem(root)
        self._tree_items.append(root)

        self._add_tree_items(self._handler.file, root)
        root.setExpanded(True)

    def _add_tree_items(
        self,
        group: h5py.Group,
        parent: QTreeWidgetItem
    ) -> None:
        """Recursively add HDF5 items to tree."""
        for name in sorted(group.keys()):
            try:
                item = group[name]
                path = item.name

                if isinstance(item, h5py.Group):
                    tree_item = QTreeWidgetItem([name])
                    tree_item.setIcon(0, self._icons["folder"])
                    tree_item.setData(0, Qt.UserRole, path)
                    tree_item.setData(0, Qt.UserRole + 1, "group")
                    self._tree_items.append(tree_item)
                    self._add_tree_items(item, tree_item)
                    parent.addChild(tree_item)

                elif isinstance(item, h5py.Dataset):
                    shape = HDF5Handler.format_shape(item.shape)
                    tree_item = QTreeWidgetItem([f"{name}  [{shape}]"])
                    tree_item.setIcon(0, self._icons["dataset"])
                    tree_item.setData(0, Qt.UserRole, path)
                    tree_item.setData(0, Qt.UserRole + 1, "dataset")
                    self._tree_items.append(tree_item)
                    parent.addChild(tree_item)
            except Exception:
                pass

    def _on_item_clicked(self, item: QTreeWidgetItem, column: int) -> None:
        """Handle tree item click."""
        path = item.data(0, Qt.UserRole)
        if not path or not self._handler.is_open:
            return

        self._selection_label.setText(f"Selected: {path}")

        try:
            h5_item = self._handler.get_item(path)

            if isinstance(h5_item, h5py.Dataset):
                self._current_dataset = h5_item
            else:
                self._current_dataset = None

            self._show_properties(h5_item, path)
            self._show_attributes(h5_item)
            self._show_preview(h5_item)
        except KeyError:
            pass

    def _on_item_expanded(self, item: QTreeWidgetItem) -> None:
        """Handle tree item expanded."""
        if item.data(0, Qt.UserRole + 1) == "group":
            item.setIcon(0, self._icons["folder_open"])

    def _on_item_collapsed(self, item: QTreeWidgetItem) -> None:
        """Handle tree item collapsed."""
        if item.data(0, Qt.UserRole + 1) == "group":
            item.setIcon(0, self._icons["folder"])

    # =========================================================================
    # View Operations
    # =========================================================================

    def _toggle_sidebar(self) -> None:
        """Toggle sidebar visibility."""
        sidebar = self._splitter.widget(0)
        if sidebar.isVisible():
            self._sidebar_width = sidebar.width()
            sidebar.hide()
            self._sidebar_action.setChecked(False)
        else:
            sidebar.show()
            self._splitter.setSizes([
                self._sidebar_width,
                self._splitter.width() - self._sidebar_width
            ])
            self._sidebar_action.setChecked(True)

    def _expand_all(self) -> None:
        """Expand all tree items."""
        self._tree.expandAll()
        for item in self._tree_items:
            if item.data(0, Qt.UserRole + 1) == "group":
                item.setIcon(0, self._icons["folder_open"])

    def _collapse_all(self) -> None:
        """Collapse all tree items (except root)."""
        self._tree.collapseAll()
        root = self._tree.topLevelItem(0)

        for item in self._tree_items:
            if item.data(0, Qt.UserRole + 1) == "group":
                if item == root:
                    item.setExpanded(True)
                    item.setIcon(0, self._icons["folder_open"])
                else:
                    item.setIcon(0, self._icons["folder"])

    # =========================================================================
    # Search
    # =========================================================================

    def _on_search(self, text: str) -> None:
        """Handle search text change."""
        self._search_results.clear()
        self._search_index = -1

        for item in self._tree_items:
            item.setBackground(0, Qt.transparent)

        if not text:
            return

        text_lower = text.lower()
        for item in self._tree_items:
            if text_lower in item.text(0).lower():
                self._search_results.append(item)
                item.setBackground(0, QColor("#264F78"))

        if self._search_results:
            self._find_next()

    def _find_next(self) -> None:
        """Find next search result."""
        if not self._search_results:
            return

        self._search_index = (self._search_index + 1) % len(self._search_results)
        item = self._search_results[self._search_index]

        # Expand parents
        parent = item.parent()
        while parent:
            parent.setExpanded(True)
            parent = parent.parent()

        self._tree.setCurrentItem(item)
        self._tree.scrollToItem(item)
        self._on_item_clicked(item, 0)

    # =========================================================================
    # Display Methods
    # =========================================================================

    def _show_properties(self, item: h5py.HLObject, path: str) -> None:
        """Show item properties in table."""
        rows = [("Path", path)]

        if isinstance(item, h5py.Dataset):
            rows.extend([
                ("Type", "Dataset"),
                ("Shape", HDF5Handler.format_shape(item.shape)),
                ("Dtype", str(item.dtype)),
                ("Size", HDF5Handler.format_size(item.nbytes)),
                ("Chunks", str(item.chunks) if item.chunks else "Contiguous"),
                ("Compression", item.compression or "None"),
            ])
        elif isinstance(item, h5py.Group):
            rows.extend([
                ("Type", "Group"),
                ("Members", str(len(item.keys()))),
            ])
        elif isinstance(item, h5py.File):
            rows.extend([
                ("Type", "HDF5 File"),
                ("Members", str(len(item.keys()))),
            ])

        self._info_table.setRowCount(len(rows))
        for i, (prop, value) in enumerate(rows):
            prop_item = QTableWidgetItem(prop)
            prop_item.setFlags(prop_item.flags() & ~Qt.ItemIsEditable)

            value_item = QTableWidgetItem(str(value))
            value_item.setFlags(value_item.flags() & ~Qt.ItemIsEditable)

            self._info_table.setItem(i, 0, prop_item)
            self._info_table.setItem(i, 1, value_item)

    def _show_attributes(self, item: h5py.HLObject) -> None:
        """Show item attributes in table."""
        attrs = dict(item.attrs)
        self._attr_table.setRowCount(len(attrs))

        tab_text = f"Attributes ({len(attrs)})" if attrs else "Attributes"
        self._tabs.setTabText(1, tab_text)

        for row, (name, value) in enumerate(attrs.items()):
            name_item = QTableWidgetItem(str(name))
            name_item.setFlags(name_item.flags() & ~Qt.ItemIsEditable)
            self._attr_table.setItem(row, 0, name_item)

            value_str = self._format_value(value)
            value_item = QTableWidgetItem(value_str)
            value_item.setFlags(value_item.flags() & ~Qt.ItemIsEditable)
            self._attr_table.setItem(row, 1, value_item)

            type_str = self._format_type(value)
            type_item = QTableWidgetItem(type_str)
            type_item.setFlags(type_item.flags() & ~Qt.ItemIsEditable)
            type_item.setForeground(Qt.gray)
            self._attr_table.setItem(row, 2, type_item)

    def _show_preview(self, item: h5py.HLObject) -> None:
        """Show data preview."""
        if not isinstance(item, h5py.Dataset):
            self._preview.setPlainText("// Select a dataset to preview data")
            return

        try:
            shape = item.shape
            dtype = item.dtype
            total = int(np.prod(shape)) if shape else 1

            lines = [
                f"// Dataset: {item.name}",
                f"// Shape: {shape}  |  Dtype: {dtype}  |  Elements: {total:,}",
                "//" + "─" * 60,
                ""
            ]

            if not shape:
                lines.append(f"value = {item[()]}")
            elif total <= 100:
                lines.append(f"data = {np.array2string(item[:], max_line_width=100)}")
            elif len(shape) == 1:
                lines.append("// First 10 elements:")
                lines.append(f"data[:10] = {item[:10]}")
                lines.append("")
                lines.append("// Last 10 elements:")
                lines.append(f"data[-10:] = {item[-10:]}")
            elif len(shape) == 2:
                r, c = min(10, shape[0]), min(10, shape[1])
                lines.append(f"// Top-left {r}×{c} preview:")
                lines.append(np.array2string(item[:r, :c], max_line_width=100))
            else:
                slices = tuple(slice(0, min(5, s)) for s in shape)
                lines.append("// First elements preview:")
                lines.append(np.array2string(item[slices], max_line_width=100))

            self._preview.setPlainText("\n".join(lines))
        except Exception as e:
            self._preview.setPlainText(f"// Error reading data:\n// {e}")

    # =========================================================================
    # Plotting
    # =========================================================================

    def _plot_1d(self) -> None:
        """Create 1D line plot."""
        if not self._current_dataset:
            QMessageBox.warning(self, "No Data", "Please select a dataset first.")
            return

        try:
            data, suffix = HDF5Handler.get_plot_data_1d(self._current_dataset)
            title = os.path.basename(self._current_dataset.name) + suffix
            self._plot_canvas.plot_line(data, title)
            self._tabs.setCurrentIndex(3)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Plot failed: {e}")

    def _plot_2d(self) -> None:
        """Create 2D heatmap."""
        if not self._current_dataset:
            QMessageBox.warning(self, "No Data", "Please select a dataset first.")
            return

        try:
            data, suffix = HDF5Handler.get_plot_data_2d(self._current_dataset)
            title = os.path.basename(self._current_dataset.name) + suffix
            self._plot_canvas.plot_heatmap(data, title)
            self._tabs.setCurrentIndex(3)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Plot failed: {e}")

    def _plot_image(self) -> None:
        """Display data as image."""
        if not self._current_dataset:
            QMessageBox.warning(self, "No Data", "Please select a dataset first.")
            return

        try:
            data, suffix = HDF5Handler.get_plot_data_2d(self._current_dataset, max_dim=2000)
            title = os.path.basename(self._current_dataset.name) + suffix
            self._plot_canvas.plot_image(data, title)
            self._tabs.setCurrentIndex(3)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Plot failed: {e}")

    # =========================================================================
    # Export
    # =========================================================================

    def _export_csv(self) -> None:
        """Export dataset to CSV."""
        if not self._current_dataset:
            QMessageBox.warning(self, "No Data", "Please select a dataset first.")
            return

        path, _ = QFileDialog.getSaveFileName(
            self, "Export to CSV", "", "CSV Files (*.csv)"
        )
        if not path:
            return

        try:
            data = self._current_dataset[:]
            if data.ndim == 1:
                np.savetxt(path, data, delimiter=",")
            else:
                np.savetxt(path, data.reshape(-1, data.shape[-1]), delimiter=",")
            QMessageBox.information(self, "Success", f"Exported to:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Export failed: {e}")

    def _export_npy(self) -> None:
        """Export dataset to NumPy format."""
        if not self._current_dataset:
            QMessageBox.warning(self, "No Data", "Please select a dataset first.")
            return

        path, _ = QFileDialog.getSaveFileName(
            self, "Export to NumPy", "", "NumPy Files (*.npy)"
        )
        if not path:
            return

        try:
            np.save(path, self._current_dataset[:])
            QMessageBox.information(self, "Success", f"Exported to:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Export failed: {e}")

    # =========================================================================
    # Context Menu
    # =========================================================================

    def _show_context_menu(self, position) -> None:
        """Show context menu for tree item."""
        item = self._tree.itemAt(position)
        if not item:
            return

        item_type = item.data(0, Qt.UserRole + 1)
        if item_type != "dataset":
            return

        menu = QMenu()
        menu.addAction(self._icons["chart"], "Plot Data", self._auto_plot)
        menu.addSeparator()
        menu.addAction(self._icons["export"], "Export to CSV...", self._export_csv)
        menu.addAction(self._icons["export"], "Export to NumPy...", self._export_npy)
        menu.exec_(self._tree.viewport().mapToGlobal(position))

    def _auto_plot(self) -> None:
        """Auto-select plot type based on data shape."""
        if not self._current_dataset:
            return

        if len(self._current_dataset.shape) == 1:
            self._plot_1d()
        else:
            self._plot_2d()

    # =========================================================================
    # Helpers
    # =========================================================================

    @staticmethod
    def _format_value(value) -> str:
        """Format attribute value for display."""
        if isinstance(value, bytes):
            return value.decode("utf-8", errors="replace")
        if isinstance(value, np.ndarray) and value.size > 20:
            return f"[{value.flat[0]}, ..., {value.flat[-1]}]"
        return str(value)

    @staticmethod
    def _format_type(value) -> str:
        """Format value type for display."""
        if isinstance(value, np.ndarray):
            return f"ndarray[{value.dtype}]"
        if isinstance(value, bytes):
            return "bytes"
        return type(value).__name__

    # =========================================================================
    # Events
    # =========================================================================

    def closeEvent(self, event) -> None:
        """Handle window close event."""
        self._close_file()
        self._save_settings()
        event.accept()
