"""
VS Code Dark+ Theme for PySide6.

Provides color palette and QSS stylesheet for VS Code-like appearance.
"""
from dataclasses import dataclass
from PySide6.QtGui import QFont, QFontDatabase


@dataclass(frozen=True)
class VSCodeColors:
    """VS Code Dark+ color palette."""

    # Backgrounds
    EDITOR_BG: str = "#1E1E1E"
    SIDEBAR_BG: str = "#252526"
    TITLEBAR_BG: str = "#3C3C3C"
    STATUSBAR_BG: str = "#007ACC"
    DROPDOWN_BG: str = "#3C3C3C"
    INPUT_BG: str = "#3C3C3C"

    # Borders
    BORDER: str = "#3C3C3C"

    # Text
    TEXT: str = "#CCCCCC"
    TEXT_INACTIVE: str = "#808080"
    TEXT_HIGHLIGHT: str = "#FFFFFF"

    # Accent
    ACCENT: str = "#007ACC"

    # Selection & Hover
    SELECTION: str = "#264F78"
    HOVER: str = "#2A2D2E"
    LIST_HOVER: str = "#2A2D2E"
    LIST_ACTIVE: str = "#094771"
    LIST_INACTIVE: str = "#37373D"

    # Tab
    TAB_ACTIVE_BG: str = "#1E1E1E"
    TAB_INACTIVE_BG: str = "#2D2D2D"
    TAB_BORDER: str = "#252526"

    # Scrollbar
    SCROLLBAR_THUMB: str = "#424242"
    SCROLLBAR_THUMB_HOVER: str = "#4F4F4F"


class VSCodeDarkTheme:
    """VS Code Dark+ theme stylesheet generator."""

    def __init__(self) -> None:
        self.colors = VSCodeColors()

    def get_stylesheet(self) -> str:
        """Generate complete QSS stylesheet."""
        c = self.colors
        return f"""
        /* ===== Global ===== */
        QMainWindow {{
            background-color: {c.EDITOR_BG};
        }}

        QWidget {{
            background-color: transparent;
            color: {c.TEXT};
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            font-size: 13px;
        }}

        /* ===== Menu Bar ===== */
        QMenuBar {{
            background-color: {c.TITLEBAR_BG};
            color: {c.TEXT};
            padding: 2px 0px;
            border: none;
        }}

        QMenuBar::item {{
            background-color: transparent;
            padding: 4px 8px;
        }}

        QMenuBar::item:selected {{
            background-color: {c.HOVER};
        }}

        QMenuBar::item:pressed {{
            background-color: {c.SELECTION};
        }}

        /* ===== Menu ===== */
        QMenu {{
            background-color: {c.DROPDOWN_BG};
            border: 1px solid {c.BORDER};
            padding: 4px 0px;
        }}

        QMenu::item {{
            padding: 6px 30px 6px 20px;
            color: {c.TEXT};
        }}

        QMenu::item:selected {{
            background-color: {c.SELECTION};
        }}

        QMenu::item:disabled {{
            color: {c.TEXT_INACTIVE};
        }}

        QMenu::separator {{
            height: 1px;
            background-color: {c.BORDER};
            margin: 4px 10px;
        }}

        /* ===== Tool Bar ===== */
        QToolBar {{
            background-color: {c.TITLEBAR_BG};
            border: none;
            border-bottom: 1px solid {c.BORDER};
            padding: 2px 4px;
            spacing: 2px;
        }}

        QToolButton {{
            background-color: transparent;
            border: none;
            border-radius: 4px;
            padding: 4px 8px;
            color: {c.TEXT};
        }}

        QToolButton:hover {{
            background-color: {c.HOVER};
        }}

        QToolButton:pressed {{
            background-color: {c.SELECTION};
        }}

        /* ===== Splitter ===== */
        QSplitter::handle {{
            background-color: {c.BORDER};
        }}

        QSplitter::handle:horizontal {{
            width: 1px;
        }}

        QSplitter::handle:hover {{
            background-color: {c.ACCENT};
        }}

        /* ===== Tree Widget ===== */
        QTreeWidget {{
            background-color: {c.SIDEBAR_BG};
            border: none;
            outline: none;
        }}

        QTreeWidget::item {{
            padding: 4px 4px;
            border-radius: 3px;
            color: {c.TEXT};
            margin: 1px 4px 1px 0px;
        }}

        QTreeWidget::item:hover {{
            background-color: {c.LIST_HOVER};
        }}

        QTreeWidget::item:selected {{
            background-color: {c.LIST_ACTIVE};
            color: {c.TEXT_HIGHLIGHT};
        }}

        QTreeWidget::item:selected:!active {{
            background-color: {c.LIST_INACTIVE};
        }}

        /* Branch styles */
        QTreeWidget::branch {{
            background: {c.SIDEBAR_BG};
        }}

        QTreeWidget::branch:has-siblings:!adjoins-item,
        QTreeWidget::branch:has-siblings:adjoins-item,
        QTreeWidget::branch:!has-children:!has-siblings:adjoins-item {{
            background: {c.SIDEBAR_BG};
        }}

        QTreeWidget::branch:selected,
        QTreeWidget::branch:has-siblings:selected,
        QTreeWidget::branch:has-children:selected {{
            background-color: {c.SIDEBAR_BG};
        }}

        QTreeWidget::branch:has-children:closed,
        QTreeWidget::branch:has-children:open {{
            background: {c.SIDEBAR_BG};
            border-image: none;
            image: none;
        }}

        QTreeWidget::branch:has-children:closed:selected,
        QTreeWidget::branch:has-children:open:selected {{
            background: {c.SIDEBAR_BG};
        }}

        /* ===== Header View ===== */
        QHeaderView {{
            background-color: {c.SIDEBAR_BG};
        }}

        QHeaderView::section {{
            background-color: {c.SIDEBAR_BG};
            color: {c.TEXT_INACTIVE};
            padding: 8px;
            border: none;
            border-bottom: 1px solid {c.BORDER};
            text-transform: uppercase;
            font-size: 11px;
            font-weight: 600;
        }}

        /* ===== Table Widget ===== */
        QTableWidget {{
            background-color: {c.EDITOR_BG};
            border: none;
            gridline-color: {c.BORDER};
            outline: none;
        }}

        QTableWidget::item {{
            padding: 8px;
            border-bottom: 1px solid {c.BORDER};
            color: {c.TEXT};
        }}

        QTableWidget::item:alternate {{
            background-color: {c.SIDEBAR_BG};
        }}

        QTableWidget::item:selected {{
            background-color: {c.SELECTION};
            color: {c.TEXT_HIGHLIGHT};
        }}

        QTableCornerButton::section {{
            background-color: {c.SIDEBAR_BG};
            border: none;
        }}

        /* ===== Tab Widget ===== */
        QTabWidget::pane {{
            background-color: {c.EDITOR_BG};
            border: none;
            border-top: 1px solid {c.BORDER};
        }}

        QTabBar::tab {{
            background-color: {c.TAB_INACTIVE_BG};
            color: {c.TEXT_INACTIVE};
            padding: 8px 16px;
            border: none;
            border-right: 1px solid {c.TAB_BORDER};
            min-width: 100px;
        }}

        QTabBar::tab:hover {{
            background-color: {c.HOVER};
        }}

        QTabBar::tab:selected {{
            background-color: {c.TAB_ACTIVE_BG};
            color: {c.TEXT_HIGHLIGHT};
            border-top: 2px solid {c.ACCENT};
        }}

        /* ===== Scroll Bar ===== */
        QScrollBar:vertical {{
            background-color: {c.EDITOR_BG};
            width: 14px;
        }}

        QScrollBar::handle:vertical {{
            background-color: {c.SCROLLBAR_THUMB};
            min-height: 20px;
            margin: 2px;
        }}

        QScrollBar::handle:vertical:hover {{
            background-color: {c.SCROLLBAR_THUMB_HOVER};
        }}

        QScrollBar::add-line:vertical,
        QScrollBar::sub-line:vertical {{
            height: 0;
        }}

        QScrollBar::add-page:vertical,
        QScrollBar::sub-page:vertical {{
            background-color: transparent;
        }}

        QScrollBar:horizontal {{
            background-color: {c.EDITOR_BG};
            height: 14px;
        }}

        QScrollBar::handle:horizontal {{
            background-color: {c.SCROLLBAR_THUMB};
            min-width: 20px;
            margin: 2px;
        }}

        QScrollBar::handle:horizontal:hover {{
            background-color: {c.SCROLLBAR_THUMB_HOVER};
        }}

        QScrollBar::add-line:horizontal,
        QScrollBar::sub-line:horizontal {{
            width: 0;
        }}

        /* ===== Line Edit ===== */
        QLineEdit {{
            background-color: {c.INPUT_BG};
            border: 1px solid {c.BORDER};
            border-radius: 4px;
            padding: 6px 8px;
            color: {c.TEXT};
            selection-background-color: {c.SELECTION};
        }}

        QLineEdit:focus {{
            border-color: {c.ACCENT};
        }}

        /* ===== Text Edit ===== */
        QTextEdit {{
            background-color: {c.EDITOR_BG};
            border: none;
            color: {c.TEXT};
            selection-background-color: {c.SELECTION};
        }}

        /* ===== Push Button ===== */
        QPushButton {{
            background-color: {c.ACCENT};
            border: none;
            border-radius: 4px;
            padding: 6px 14px;
            color: white;
            font-weight: 500;
        }}

        QPushButton:hover {{
            background-color: #1C97EA;
        }}

        QPushButton:pressed {{
            background-color: #0062A3;
        }}

        QPushButton:disabled {{
            background-color: {c.BORDER};
            color: {c.TEXT_INACTIVE};
        }}

        QPushButton[secondary="true"] {{
            background-color: {c.DROPDOWN_BG};
            border: 1px solid {c.BORDER};
            color: {c.TEXT};
        }}

        QPushButton[secondary="true"]:hover {{
            background-color: {c.HOVER};
        }}

        /* ===== Status Bar ===== */
        QStatusBar {{
            background-color: {c.STATUSBAR_BG};
            color: white;
            border: none;
            min-height: 22px;
        }}

        QStatusBar::item {{
            border: none;
        }}

        QStatusBar QLabel {{
            color: white;
            padding: 0px 8px;
            font-size: 12px;
        }}

        /* ===== Labels ===== */
        QLabel {{
            color: {c.TEXT};
            background-color: transparent;
        }}

        QLabel[heading="true"] {{
            color: {c.TEXT_INACTIVE};
            font-size: 11px;
            font-weight: 600;
            text-transform: uppercase;
            padding: 8px 12px;
        }}

        /* ===== ToolTip ===== */
        QToolTip {{
            background-color: {c.DROPDOWN_BG};
            color: {c.TEXT};
            border: 1px solid {c.BORDER};
            padding: 4px 8px;
        }}

        /* ===== Message Box ===== */
        QMessageBox {{
            background-color: {c.EDITOR_BG};
        }}

        QMessageBox QLabel {{
            color: {c.TEXT};
        }}

        QMessageBox QPushButton {{
            min-width: 80px;
        }}
        """

    @staticmethod
    def get_monospace_font() -> QFont:
        """Get monospace font for code/data display."""
        preferred = [
            "Cascadia Code", "Fira Code", "JetBrains Mono",
            "Consolas", "Monaco", "monospace"
        ]
        available = QFontDatabase.families()

        for font_name in preferred:
            if font_name in available:
                return QFont(font_name, 11)

        font = QFont()
        font.setStyleHint(QFont.Monospace)
        font.setPointSize(11)
        return font
