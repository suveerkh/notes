import os
import re
import datetime
import hashlib

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTextEdit, QLineEdit, QPushButton, QLabel, QListWidget,
    QListWidgetItem, QFrame, QAbstractItemView,
    QMenu, QMessageBox, QStackedWidget, QComboBox,
    QFileDialog, QDialog, QSizePolicy, QApplication
)
from PyQt6.QtCore import Qt, QSize, QTimer, QUrl, QSettings
from PyQt6.QtGui import (
    QFont, QIcon, QTextCursor, QTextListFormat,
    QTextCharFormat, QTextDocument,
    QDesktopServices, QPixmap, QKeySequence
)
from PyQt6.QtPrintSupport import QPrinter

from db import NoteManager
from constants import TRASH_SVG, NOTE_SVG, SUN_SVG, MOON_SVG, LOCK_SVG
from styles import get_stylesheet, DARK_COLORS, LIGHT_COLORS
from ui.widgets import NoteWidget, CheckableTextEdit, TransientListWidget
from ui.dialogs import PasscodeDialog, ConfirmDialog


class PhantomNotesApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = NoteManager()
        self.db.auto_cleanup_trash()
        self.current_note_id = None
        self.is_trash_mode = False
        self.settings = QSettings("PhantomNotes", "Config")
        self.is_dark_mode = self.settings.value("is_dark_mode", True, type=bool)

        self._autosave_timer = QTimer()
        self._autosave_timer.setSingleShot(True)
        self._autosave_timer.timeout.connect(self._autosave)

        self._recall_timer = QTimer()
        self._recall_timer.setSingleShot(True)
        self._recall_timer.timeout.connect(self._run_phantom_recall)

        self.setWindowTitle("Phantom Notes")
        self.setMinimumSize(800, 560)
        self.resize(1120, 740)

        root = QWidget()
        self.setCentralWidget(root)
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        self._build_nav_rail(root_layout)
        self._build_list_panel(root_layout)
        self._build_editor_panel(root_layout)

        self.apply_styles()
        self.refresh_notes_list()
        self.check_passcode_startup()

    # ══════════════════════════════════════════════════════
    # NAV RAIL  (leftmost column, 60px)
    # ══════════════════════════════════════════════════════

    def _build_nav_rail(self, parent):
        rail = QWidget()
        rail.setObjectName("NavRail")
        rail.setFixedWidth(64)
        self.nav_panel = rail
        layout = QVBoxLayout(rail)
        layout.setContentsMargins(10, 16, 10, 12)
        layout.setSpacing(4)

        # New note button
        self.btn_new = QPushButton("+")
        self.btn_new.setObjectName("NewBtn")
        self.btn_new.setFixedSize(40, 40)
        self.btn_new.setToolTip("New Note  ⌘N")
        self.btn_new.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_new.clicked.connect(self.create_new_note)
        self.btn_new.setShortcut(QKeySequence.StandardKey.New)
        layout.addWidget(self.btn_new, alignment=Qt.AlignmentFlag.AlignHCenter)

        layout.addSpacing(8)

        # Trash toggle
        self.btn_trash = QPushButton()
        self.btn_trash.setObjectName("NavBtn")
        self.btn_trash.setIconSize(QSize(18, 18))
        self.btn_trash.setToolTip("Trash")
        self.btn_trash.setFixedSize(40, 40)
        self.btn_trash.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_trash.clicked.connect(self.toggle_trash_mode)
        layout.addWidget(self.btn_trash, alignment=Qt.AlignmentFlag.AlignHCenter)

        layout.addStretch()

        # Bottom actions
        self.btn_theme = QPushButton()
        self.btn_theme.setObjectName("NavBtn")
        self.btn_theme.setIconSize(QSize(17, 17))
        self.btn_theme.setToolTip("Toggle Theme")
        self.btn_theme.setFixedSize(40, 40)
        self.btn_theme.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_theme.clicked.connect(self.toggle_theme)
        layout.addWidget(self.btn_theme, alignment=Qt.AlignmentFlag.AlignHCenter)

        self.btn_lock = QPushButton()
        self.btn_lock.setObjectName("NavBtn")
        self.btn_lock.setIconSize(QSize(17, 17))
        self.btn_lock.setToolTip("Passcode")
        self.btn_lock.setFixedSize(40, 40)
        self.btn_lock.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_lock.clicked.connect(self.toggle_settings)
        layout.addWidget(self.btn_lock, alignment=Qt.AlignmentFlag.AlignHCenter)

        parent.addWidget(rail)

    # ══════════════════════════════════════════════════════
    # LIST PANEL  (notes list, 280px)
    # ══════════════════════════════════════════════════════

    def _build_list_panel(self, parent):
        panel = QWidget()
        panel.setObjectName("ListPanel")
        panel.setFixedWidth(272)
        self.list_panel = panel
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header — title + search pinned to top
        header = QWidget()
        header.setObjectName("ListPanel")
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(14, 16, 14, 10)
        header_layout.setSpacing(10)
        header.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)

        self.lbl_panel_title = QLabel("Notes")
        self.lbl_panel_title.setObjectName("PanelTitle")
        self.lbl_panel_title.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        header_layout.addWidget(self.lbl_panel_title)

        self.search_bar = QLineEdit()
        self.search_bar.setObjectName("SearchBar")
        self.search_bar.setPlaceholderText("Search notes...")
        self.search_bar.setFixedHeight(30)
        self.search_bar.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.search_bar.textChanged.connect(self.refresh_notes_list)
        header_layout.addWidget(self.search_bar)

        layout.addWidget(header)

        # Thin divider under header
        div = QFrame()
        div.setObjectName("FmtDivider")
        div.setFrameShape(QFrame.Shape.HLine)
        div.setFixedHeight(1)
        layout.addWidget(div)

        # Notes list
        self.notes_list = TransientListWidget()
        self.notes_list.setObjectName("NotesList")
        self.notes_list.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.notes_list.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.notes_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.notes_list.setSpacing(0)
        self.notes_list.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.notes_list.itemClicked.connect(self._on_note_clicked)
        layout.addWidget(self.notes_list, stretch=1)

        # Empty + feedback labels — fixed height, at bottom
        self.lbl_empty = QLabel("No notes yet.\nPress + to get started.")
        self.lbl_empty.setObjectName("EmptyStateLabel")
        self.lbl_empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_empty.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        self.lbl_empty.setVisible(False)
        layout.addWidget(self.lbl_empty, stretch=1)

        self.lbl_feedback = QLabel("")
        self.lbl_feedback.setObjectName("FeedbackLabel")
        self.lbl_feedback.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_feedback.setWordWrap(True)
        self.lbl_feedback.setVisible(False)
        self.lbl_feedback.setContentsMargins(12, 6, 12, 10)
        layout.addWidget(self.lbl_feedback)

        parent.addWidget(panel)

    # ══════════════════════════════════════════════════════
    # EDITOR PANEL  (right, flex width)
    # ══════════════════════════════════════════════════════

    def _build_editor_panel(self, parent):
        self.editor_container = QWidget()
        self.editor_container.setObjectName("EditorBg")
        outer = QVBoxLayout(self.editor_container)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        self.editor_stack = QStackedWidget()
        outer.addWidget(self.editor_stack)

        self._build_editor_empty_page()
        self._build_editor_note_page()
        self._build_help_page()

        parent.addWidget(self.editor_container, stretch=1)

    def _build_editor_empty_page(self):
        page = QWidget()
        page.setObjectName("EditorBg")
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(6)

        lbl_title = QLabel("Phantom Notes")
        lbl_title.setObjectName("EditorEmptyTitle")
        lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(lbl_title)

        lbl_sub = QLabel("Press ⌘N to write something.")
        lbl_sub.setObjectName("EditorEmptySubtitle")
        lbl_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(lbl_sub)

        layout.addSpacing(40)

        brand = QLabel("MADE BY PHANTOM")
        brand.setObjectName("BrandWatermark")
        brand.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(brand)

        self.editor_stack.addWidget(page)   # index 0

    def _build_editor_note_page(self):
        page = QWidget()
        page.setObjectName("EditorBg")
        page_layout = QVBoxLayout(page)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.setSpacing(0)

        # ── Top action bar ──
        topbar = QWidget()
        topbar.setObjectName("EditorTopBar")
        topbar.setFixedHeight(48)
        topbar_layout = QHBoxLayout(topbar)
        topbar_layout.setContentsMargins(20, 0, 16, 0)
        topbar_layout.setSpacing(4)

        self.lbl_editor_meta = QLabel()
        self.lbl_editor_meta.setObjectName("EditorMeta")
        topbar_layout.addWidget(self.lbl_editor_meta)
        topbar_layout.addStretch()

        self.btn_help = QPushButton("?")
        self.btn_help.setObjectName("EditorActionBtn")
        self.btn_help.setFixedSize(30, 30)
        self.btn_help.setToolTip("Help")
        self.btn_help.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_help.clicked.connect(self.show_help_page)
        topbar_layout.addWidget(self.btn_help)

        self.btn_note_menu = QPushButton("⋯")
        self.btn_note_menu.setObjectName("EditorActionBtn")
        self.btn_note_menu.setFixedSize(30, 30)
        self.btn_note_menu.setToolTip("More options")
        self.btn_note_menu.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_note_menu.clicked.connect(self.show_note_menu)
        topbar_layout.addWidget(self.btn_note_menu)

        self.btn_close_editor = QPushButton("×")
        self.btn_close_editor.setObjectName("EditorActionBtn")
        self.btn_close_editor.setFixedSize(30, 30)
        self.btn_close_editor.setToolTip("Close editor")
        self.btn_close_editor.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_close_editor.clicked.connect(self.close_editor)
        topbar_layout.addWidget(self.btn_close_editor)

        page_layout.addWidget(topbar)

        # ── Format toolbar ──
        self._build_format_bar(page_layout)

        # ── Title ──
        title_container = QWidget()
        title_container.setObjectName("EditorBg")
        title_layout = QHBoxLayout(title_container)
        title_layout.setContentsMargins(36, 24, 36, 4)

        self.note_title = QLineEdit()
        self.note_title.setObjectName("NoteTitle")
        self.note_title.setPlaceholderText("Title")
        self.note_title.textChanged.connect(self._schedule_autosave)
        title_layout.addWidget(self.note_title)
        page_layout.addWidget(title_container)

        # ── Phantom Recall banner ──
        self.recall_banner = QWidget()
        self.recall_banner.setObjectName("RecallBanner")
        self.recall_banner.setVisible(False)
        recall_layout = QHBoxLayout(self.recall_banner)
        recall_layout.setContentsMargins(36, 0, 36, 0)
        recall_layout.setSpacing(8)

        self.lbl_recall = QLabel()
        self.lbl_recall.setObjectName("RecallLabel")

        self.btn_recall_open = QPushButton("View note →")
        self.btn_recall_open.setObjectName("RecallBtn")
        self.btn_recall_open.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_recall_open.setFixedHeight(22)
        self.btn_recall_open.clicked.connect(self._open_recall_note)

        btn_recall_dismiss = QPushButton("×")
        btn_recall_dismiss.setObjectName("RecallDismiss")
        btn_recall_dismiss.setFixedSize(20, 20)
        btn_recall_dismiss.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_recall_dismiss.clicked.connect(lambda: self.recall_banner.setVisible(False))

        recall_layout.addWidget(self.lbl_recall)
        recall_layout.addStretch()
        recall_layout.addWidget(self.btn_recall_open)
        recall_layout.addWidget(btn_recall_dismiss)
        page_layout.addWidget(self.recall_banner)

        self._recall_note_id = None

        # ── Body ──
        self.note_body = CheckableTextEdit()
        self.note_body.setObjectName("NoteBody")
        self.note_body.setPlaceholderText("")  # disabled — custom paintEvent handles this
        self.note_body._placeholder_text = "Start writing…"
        self.note_body.document().setDocumentMargin(36)
        self.note_body.setContentsMargins(0, 0, 0, 0)
        self.note_body.cursorPositionChanged.connect(self._sync_fmt_buttons)
        self.note_body.textChanged.connect(self._schedule_autosave)
        self.note_body.textChanged.connect(self._update_word_count)
        self.note_body.textChanged.connect(self._check_phantom_recall)
        page_layout.addWidget(self.note_body)

        # ── Attachments ──
        self._build_attach_section(page_layout)

        self.editor_stack.addWidget(page)   # index 1

    def _build_format_bar(self, parent):
        bar = QWidget()
        bar.setObjectName("FormatBar")
        bar.setFixedHeight(44)
        bar_layout = QHBoxLayout(bar)
        bar_layout.setContentsMargins(36, 0, 36, 0)
        bar_layout.setSpacing(2)

        def fmt(label, slot, checkable=True, tip="", shortcut=None):
            btn = QPushButton(label)
            btn.setObjectName("FmtBtn")
            btn.setCheckable(checkable)
            btn.setFixedSize(36, 32)
            btn.setToolTip(tip)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(slot)
            if shortcut:
                btn.setShortcut(shortcut)
            return btn

        self.btn_bold      = fmt("B",  self.toggle_bold,      tip="Bold ⌘B",       shortcut=QKeySequence.StandardKey.Bold)
        self.btn_italic    = fmt("I",  self.toggle_italic,    tip="Italic ⌘I",     shortcut=QKeySequence.StandardKey.Italic)
        self.btn_underline = fmt("U",  self.toggle_underline, tip="Underline ⌘U",  shortcut=QKeySequence.StandardKey.Underline)
        self.btn_strike    = fmt("S",  self.toggle_strike,    tip="Strikethrough")
        self.btn_bullet    = fmt("•",  self.toggle_bullet,    tip="Bullet list",   checkable=False)
        self.btn_num       = fmt("1.", self.toggle_numbered,  tip="Numbered list", checkable=False)
        self.btn_check     = fmt("☑",  self.insert_check,     tip="Checklist",     checkable=False)

        self.btn_bold.setStyleSheet("font-weight: 800; font-size: 14px;")
        self.btn_italic.setStyleSheet("font-style: italic; font-size: 14px;")
        self.btn_underline.setStyleSheet("text-decoration: underline; font-size: 14px;")
        self.btn_strike.setStyleSheet("text-decoration: line-through; font-size: 14px;")

        self.size_box = QComboBox()
        self.size_box.setObjectName("SizeBox")
        self.size_box.addItems(["10","12","13","14","16","18","20","24","32","48"])
        self.size_box.setCurrentIndex(3)
        self.size_box.setFixedWidth(60)
        self.size_box.setFixedHeight(32)
        self.size_box.currentTextChanged.connect(lambda s: self.note_body.setFontPointSize(int(s)))

        def divider():
            d = QFrame()
            d.setObjectName("FmtDivider")
            d.setFrameShape(QFrame.Shape.VLine)
            d.setFixedWidth(1)
            d.setFixedHeight(20)
            return d

        for w in [self.btn_bold, self.btn_italic, self.btn_underline, self.btn_strike,
                  divider(),
                  self.btn_bullet, self.btn_num, self.btn_check,
                  divider(),
                  self.size_box]:
            bar_layout.addWidget(w, alignment=Qt.AlignmentFlag.AlignVCenter)
        bar_layout.addStretch()

        parent.addWidget(bar)

    def _build_attach_section(self, parent):
        section = QWidget()
        section.setObjectName("AttachSection")
        layout = QVBoxLayout(section)
        layout.setContentsMargins(36, 8, 36, 14)
        layout.setSpacing(6)

        # Header row
        hdr_row = QHBoxLayout()
        hdr_row.setSpacing(8)

        hdr = QLabel("ATTACHMENTS")
        hdr.setObjectName("AttachHeader")

        self.btn_add_attach = QPushButton("+ Add file")
        self.btn_add_attach.setObjectName("AttachAddBtn")
        self.btn_add_attach.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_add_attach.setFixedHeight(22)
        self.btn_add_attach.clicked.connect(self._add_attachment)

        hdr_row.addWidget(hdr)
        hdr_row.addStretch()
        hdr_row.addWidget(self.btn_add_attach)
        layout.addLayout(hdr_row)

        # Attachment rows container
        self.attach_rows_widget = QWidget()
        self.attach_rows_widget.setObjectName("AttachSection")
        self.attach_rows_layout = QVBoxLayout(self.attach_rows_widget)
        self.attach_rows_layout.setContentsMargins(0, 0, 0, 0)
        self.attach_rows_layout.setSpacing(3)
        layout.addWidget(self.attach_rows_widget)

        parent.addWidget(section)

    def _build_help_page(self):
        page = QWidget()
        page.setObjectName("EditorBg")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(40, 28, 40, 28)
        layout.setSpacing(14)

        hdr = QHBoxLayout()
        lbl = QLabel("Keyboard Shortcuts & Help")
        lbl.setObjectName("EditorEmptyTitle")
        lbl.setStyleSheet("font-size: 18px; background: transparent;")

        btn_close = QPushButton("×")
        btn_close.setObjectName("EditorActionBtn")
        btn_close.setFixedSize(30, 30)
        btn_close.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_close.clicked.connect(lambda: self.editor_stack.setCurrentIndex(0 if not self.current_note_id else 1))
        hdr.addWidget(lbl)
        hdr.addStretch()
        hdr.addWidget(btn_close)
        layout.addLayout(hdr)

        help_body = QTextEdit()
        help_body.setObjectName("NoteBody")
        help_body.setReadOnly(True)
        help_body.setFrameShape(QFrame.Shape.NoFrame)
        help_body.setHtml(f"""
            <style>
                body {{ font-size: 13px; line-height: 1.8; color: {"#f2f2f7" if self.is_dark_mode else "#1c1c1e"}; }}
                h4 {{ font-size: 11px; letter-spacing: 0.8px; color: #8e8e93;
                     text-transform: uppercase; margin: 18px 0 6px; }}
                p {{ margin: 3px 0; }}
                kbd {{
                    color: {"#f2f2f7" if self.is_dark_mode else "#1c1c1e"};
                    border: 1px solid {"#48484a" if self.is_dark_mode else "#c7c7cc"};
                    border-radius: 5px;
                    padding: 1px 7px;
                    font-family: monospace;
                    font-size: 12px;
                    background: transparent;
                }}
            </style>
            <h4>Notes</h4>
            <p><kbd>⌘N</kbd> &nbsp; New note</p>
            <h4>Formatting</h4>
            <p><kbd>⌘B</kbd> Bold &nbsp;&nbsp; <kbd>⌘I</kbd> Italic &nbsp;&nbsp; <kbd>⌘U</kbd> Underline</p>
            <h4>Search</h4>
            <p>Click the search bar and type — searches title, body, and tags.</p>
            <h4>Tags</h4>
            <p>Type <kbd>#hashtag</kbd> anywhere in a note. Tags appear as pills in the list.</p>
            <h4>Trash</h4>
            <p>Deleted notes stay in Trash for 28 days, then are auto-removed.</p>
            <h4>Attachments</h4>
            <p>Click <b>+ Add file</b> in the editor. Double-click to open. Right-click to remove.</p>
            <h4>Autosave</h4>
            <p>Notes save automatically 2 seconds after you stop typing.</p>
            <h4>Phantom Recall</h4>
            <p>When writing, a banner appears if a similar past note is detected. Click to open it.</p>
        """)
        layout.addWidget(help_body)

        brand = QLabel("MADE BY PHANTOM")
        brand.setObjectName("BrandWatermark")
        brand.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(brand)

        self.editor_stack.addWidget(page)  # index 2

    # ══════════════════════════════════════════════════════
    # STYLES
    # ══════════════════════════════════════════════════════

    def apply_styles(self):
        self._update_icons()
        self.setStyleSheet(get_stylesheet(DARK_COLORS if self.is_dark_mode else LIGHT_COLORS))

    def toggle_theme(self):
        self.is_dark_mode = not self.is_dark_mode
        self.settings.setValue("is_dark_mode", self.is_dark_mode)
        self.apply_styles()
        self.refresh_notes_list()

    def _update_icons(self):
        c = "#8e8e93"
        self.btn_trash.setIcon(self._svg_icon(NOTE_SVG if self.is_trash_mode else TRASH_SVG, c))
        self.btn_theme.setIcon(self._svg_icon(SUN_SVG if self.is_dark_mode else MOON_SVG, c))
        self.btn_lock.setIcon(self._svg_icon(LOCK_SVG, c))

    def _svg_icon(self, svg, color):
        px = QPixmap()
        px.loadFromData(svg.replace("{color}", color).encode())
        return QIcon(px)

    # ══════════════════════════════════════════════════════
    # NOTES LIST
    # ══════════════════════════════════════════════════════

    def refresh_notes_list(self):
        query = self.search_bar.text()
        notes = self.db.get_notes(query, deleted=self.is_trash_mode)
        self.notes_list.clear()

        has = bool(notes)
        self.notes_list.setVisible(has)
        self.lbl_empty.setVisible(not has)
        if not has:
            if self.is_trash_mode:
                self.lbl_empty.setText("Trash is empty.")
            elif query:
                self.lbl_empty.setText(f'No results for "{query}".')
            else:
                self.lbl_empty.setText("No notes yet.\nPress + to start.")

        for note_id, title, content, tags, ts, edited_ts, is_pinned in notes:
            dt = datetime.datetime.fromisoformat(ts)
            delta = datetime.datetime.now() - dt
            if delta.days == 0:
                time_str = dt.strftime("%H:%M")
            elif delta.days == 1:
                time_str = "Yesterday"
            elif delta.days < 7:
                time_str = dt.strftime("%A")
            else:
                time_str = dt.strftime("%b %d")

            clean = re.sub('<[^<]+?>', '', content).strip()
            snippet = (clean[:70] + "…") if len(clean) > 70 else clean

            item = QListWidgetItem()
            widget = NoteWidget(note_id, title, snippet, tags, time_str, is_pinned, self)
            item.setSizeHint(widget.sizeHint())
            self.notes_list.addItem(item)
            self.notes_list.setItemWidget(item, widget)

        # Trash badge
        count = len(self.db.get_notes(deleted=True))
        self.btn_trash.setToolTip(f"Trash ({count})" if count else "Trash")

    def _on_note_clicked(self, item):
        w = self.notes_list.itemWidget(item)
        if w:
            self.open_editor(w.note_id)

    # ══════════════════════════════════════════════════════
    # EDITOR
    # ══════════════════════════════════════════════════════

    def create_new_note(self):
        self.db.add_note("", "")
        notes = self.db.get_notes()
        if notes:
            self.refresh_notes_list()
            self.open_editor(notes[0][0])

    def open_editor(self, note_id):
        if self.current_note_id and self.current_note_id != note_id:
            self._save_current()

        self.current_note_id = note_id
        notes = self.db.get_notes()
        note = next((n for n in notes if n[0] == note_id), None)
        if not note:
            return

        _, title, content, _, ts, edited_ts, _ = note
        self.note_title.blockSignals(True)
        self.note_body.blockSignals(True)
        self.note_title.setText(title or "")
        self.note_body.setPlainText(content or "")
        self.note_title.blockSignals(False)
        self.note_body.blockSignals(False)

        self._load_attachments(note_id)
        self._refresh_meta(ts, edited_ts, content)
        self.editor_stack.setCurrentIndex(1)
        self.note_title.setFocus()
        self._set_dim(True)

    def close_editor(self):
        self._save_current()
        self.editor_stack.setCurrentIndex(0)
        self.current_note_id = None
        self._set_dim(False)

    def _set_dim(self, dimmed: bool):
        self.nav_panel.setObjectName("NavRailDim" if dimmed else "NavRail")
        self.list_panel.setObjectName("ListPanelDim" if dimmed else "ListPanel")
        # Force style refresh
        self.nav_panel.style().unpolish(self.nav_panel)
        self.nav_panel.style().polish(self.nav_panel)
        self.list_panel.style().unpolish(self.list_panel)
        self.list_panel.style().polish(self.list_panel)

    def _save_current(self):
        if self.current_note_id:
            # Save as plain text to avoid Qt internal HTML stylesheet pollution
            content = self.note_body.toPlainText().strip()
            self.db.update_note(
                self.current_note_id,
                self.note_title.text().strip(),
                content
            )
            self.refresh_notes_list()

    def _autosave(self):
        self._save_current()

    def _schedule_autosave(self):
        if self.current_note_id:
            self._autosave_timer.start(400)

    def _refresh_meta(self, ts, edited_ts, content):
        created = datetime.datetime.fromisoformat(ts).strftime("%b %d, %Y")
        meta = f"Created {created}"
        if edited_ts:
            edited = datetime.datetime.fromisoformat(edited_ts).strftime("%b %d")
            meta += f"  ·  Edited {edited}"
        clean = re.sub('<[^<]+?>', '', content).strip()
        wc = len(clean.split()) if clean else 0
        meta += f"  ·  {wc} words"
        self.lbl_editor_meta.setText(meta)

    def _update_word_count(self):
        if not self.current_note_id:
            return
        wc = len(self.note_body.toPlainText().split())
        base = re.sub(r'  ·  \d+ words', '', self.lbl_editor_meta.text())
        self.lbl_editor_meta.setText(f"{base}  ·  {wc} words")

    def show_note_menu(self):
        menu = QMenu(self)
        exp_pdf = menu.addAction("Export as PDF")
        exp_txt = menu.addAction("Export as Text")
        menu.addSeparator()
        pin_note = menu.addAction("Pin Note")
        menu.addSeparator()
        del_note = menu.addAction("Move to Trash")
        pos = self.btn_note_menu.mapToGlobal(self.btn_note_menu.rect().bottomRight())
        action = menu.exec(pos)
        if action == del_note:
            self.request_delete(self.current_note_id)
        elif action == exp_pdf:
            self._export(self.current_note_id, "pdf")
        elif action == exp_txt:
            self._export(self.current_note_id, "txt")
        elif action == pin_note:
            self.toggle_pin(self.current_note_id, True)

    def show_help_page(self):
        self._save_current()
        self.editor_stack.setCurrentIndex(2)

    # ══════════════════════════════════════════════════════
    # NOTE ACTIONS
    # ══════════════════════════════════════════════════════

    def toggle_pin(self, note_id, new_status):
        self.db.set_pin_status(note_id, new_status)
        self.refresh_notes_list()

    def request_delete(self, note_id):
        if self.is_trash_mode:
            title = "Delete Permanently?"
            msg = "This note will be gone forever."
            label = "Delete"
        else:
            title = "Move to Trash?"
            msg = "You can restore it from Trash within 28 days."
            label = "Move to Trash"

        dlg = ConfirmDialog(
            self, title=title, message=msg,
            confirm_label=label, danger=True,
            is_dark_mode=self.is_dark_mode
        )
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return

        if self.is_trash_mode:
            self.db.permanently_delete_note(note_id)
            self._feedback("Deleted permanently.")
        else:
            self.db.delete_note(note_id)
            self._feedback("Moved to Trash.")
        if self.current_note_id == note_id:
            self.editor_stack.setCurrentIndex(0)
            self.current_note_id = None
            self._set_dim(False)
        self.refresh_notes_list()

    def restore_note(self, note_id):
        self.db.restore_note(note_id)
        self.refresh_notes_list()
        self._feedback("Note restored.")

    def _check_phantom_recall(self):
        # Debounce — only run recall check 1.5s after typing stops
        if self.current_note_id:
            self._recall_timer.start(1500)

    def _run_phantom_recall(self):
        if not self.current_note_id:
            return
        text = self.note_body.toPlainText()
        result = self.db.find_similar_context(text, current_note_id=self.current_note_id)
        if result:
            self._recall_note_id = result["note_id"]
            self.lbl_recall.setText(
                f"Phantom Recall  ·  \"{result['title']}\" from {result['time']}"
            )
            self.recall_banner.setVisible(True)
        else:
            self.recall_banner.setVisible(False)
            self._recall_note_id = None

    def _open_recall_note(self):
        if self._recall_note_id:
            self.open_editor(self._recall_note_id)

    def _feedback(self, msg):
        self.lbl_feedback.setText(msg)
        self.lbl_feedback.setVisible(True)
        QTimer.singleShot(2500, lambda: self.lbl_feedback.setVisible(False))

    def toggle_trash_mode(self):
        self.is_trash_mode = not self.is_trash_mode
        self.btn_new.setVisible(not self.is_trash_mode)
        self.lbl_panel_title.setText("Trash" if self.is_trash_mode else "Notes")
        self._update_icons()
        self.refresh_notes_list()

    # ══════════════════════════════════════════════════════
    # ATTACHMENTS
    # ══════════════════════════════════════════════════════

    def _load_attachments(self, note_id):
        while self.attach_rows_layout.count():
            item = self.attach_rows_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        style = QApplication.style()
        file_icon = style.standardIcon(style.StandardPixmap.SP_FileIcon)
        c = DARK_COLORS if self.is_dark_mode else LIGHT_COLORS

        for att_id, path, name in self.db.get_attachments(note_id):
            chip = QWidget()
            chip.setStyleSheet(f"""
                QWidget {{
                    background-color: {c["hover"]};
                    border: 1px solid {c["divider"]};
                    border-radius: 8px;
                }}
            """)
            chip_layout = QHBoxLayout(chip)
            chip_layout.setContentsMargins(8, 5, 6, 5)
            chip_layout.setSpacing(6)

            icon_lbl = QLabel()
            icon_lbl.setPixmap(file_icon.pixmap(13, 13))
            icon_lbl.setStyleSheet("background: transparent; border: none;")
            icon_lbl.setFixedWidth(16)

            name_lbl = QLabel(name)
            name_lbl.setStyleSheet(
                f"color: {c['text_dim']}; font-size: 12px;"
                "background: transparent; border: none;"
            )
            name_lbl.setCursor(Qt.CursorShape.PointingHandCursor)
            name_lbl.setToolTip(f"Double-click to open")
            name_lbl.mouseDoubleClickEvent = lambda e, p=path: self._open_attachment_path(p)

            btn_x = QPushButton("×")
            btn_x.setFixedSize(16, 16)
            btn_x.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_x.setToolTip("Remove")
            btn_x.setStyleSheet(f"""
                QPushButton {{
                    background: transparent; border: none;
                    color: {c["text_muted"]}; font-size: 14px; padding: 0px;
                    border-radius: 3px;
                }}
                QPushButton:hover {{ color: {c["danger"]}; }}
            """)
            btn_x.clicked.connect(lambda checked, aid=att_id: self._remove_attachment(aid))

            chip_layout.addWidget(icon_lbl)
            chip_layout.addWidget(name_lbl, stretch=1)
            chip_layout.addWidget(btn_x)
            self.attach_rows_layout.addWidget(chip)

    def _open_attachment_path(self, path):
        if path and os.path.exists(path):
            QDesktopServices.openUrl(QUrl.fromLocalFile(path))
        else:
            QMessageBox.warning(self, "Not Found", "File not found — it may have been moved.")

    def _remove_attachment(self, attachment_id):
        self.db.delete_attachment(attachment_id)
        self._load_attachments(self.current_note_id)

    def _add_attachment(self):
        if not self.current_note_id:
            return
        path, _ = QFileDialog.getOpenFileName(self, "Attach File")
        if path:
            self.db.add_attachment(self.current_note_id, path)
            self._load_attachments(self.current_note_id)

    # ══════════════════════════════════════════════════════
    # EXPORT
    # ══════════════════════════════════════════════════════

    def _export(self, note_id, fmt):
        notes = self.db.get_notes(deleted=self.is_trash_mode)
        note = next((n for n in notes if n[0] == note_id), None)
        if not note:
            return
        _, title, content, _, _, _, _ = note
        title = title or "Untitled"
        if fmt == "pdf":
            fn, _ = QFileDialog.getSaveFileName(self, "Export PDF", f"{title}.pdf", "PDF (*.pdf)")
            if fn:
                from PyQt6.QtGui import QTextDocument
                printer = QPrinter(QPrinter.PrinterMode.HighResolution)
                printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
                printer.setOutputFileName(fn)
                doc = QTextDocument()
                doc.setPlainText(f"{title}\n\n{content}")
                doc.print_(printer)
        elif fmt == "txt":
            fn, _ = QFileDialog.getSaveFileName(self, "Export Text", f"{title}.txt", "Text (*.txt)")
            if fn:
                with open(fn, 'w', encoding='utf-8') as f:
                    f.write(f"{title}\n{'='*len(title)}\n\n{content}")

    # ══════════════════════════════════════════════════════
    # FORMAT ACTIONS
    # ══════════════════════════════════════════════════════

    def toggle_bold(self):
        fmt = QTextCharFormat()
        fmt.setFontWeight(QFont.Weight.Bold if self.btn_bold.isChecked() else QFont.Weight.Normal)
        self.note_body.mergeCurrentCharFormat(fmt)

    def toggle_italic(self):
        fmt = QTextCharFormat()
        fmt.setFontItalic(self.btn_italic.isChecked())
        self.note_body.mergeCurrentCharFormat(fmt)

    def toggle_underline(self):
        fmt = QTextCharFormat()
        fmt.setFontUnderline(self.btn_underline.isChecked())
        self.note_body.mergeCurrentCharFormat(fmt)

    def toggle_strike(self):
        fmt = QTextCharFormat()
        fmt.setFontStrikeOut(self.btn_strike.isChecked())
        self.note_body.mergeCurrentCharFormat(fmt)

    def toggle_bullet(self):
        cur = self.note_body.textCursor()
        cl = cur.currentList()
        if cl and cl.format().style() == QTextListFormat.Style.ListDisc:
            # Remove list
            fmt = cur.blockFormat()
            fmt.setObjectIndex(-1)
            cur.setBlockFormat(fmt)
        else:
            cur.createList(QTextListFormat.Style.ListDisc)
        self.note_body.setTextCursor(cur)
        self.note_body.setFocus()

    def toggle_numbered(self):
        cur = self.note_body.textCursor()
        cl = cur.currentList()
        if cl and cl.format().style() == QTextListFormat.Style.ListDecimal:
            fmt = cur.blockFormat()
            fmt.setObjectIndex(-1)
            cur.setBlockFormat(fmt)
        else:
            cur.createList(QTextListFormat.Style.ListDecimal)
        self.note_body.setTextCursor(cur)
        self.note_body.setFocus()

    def insert_check(self):
        cur = self.note_body.textCursor()
        # Insert on new line if current line has content
        if cur.block().text().strip():
            cur.movePosition(QTextCursor.MoveOperation.EndOfBlock)
            cur.insertText("\n")
        cur.insertText("☐ ")
        self.note_body.setTextCursor(cur)
        self.note_body.setFocus()

    def _sync_fmt_buttons(self):
        fmt = self.note_body.currentCharFormat()
        self.btn_bold.setChecked(fmt.fontWeight() == QFont.Weight.Bold)
        self.btn_italic.setChecked(fmt.fontItalic())
        self.btn_underline.setChecked(fmt.fontUnderline())
        self.btn_strike.setChecked(fmt.fontStrikeOut())

    # ══════════════════════════════════════════════════════
    # SECURITY
    # ══════════════════════════════════════════════════════

    def check_passcode_startup(self):
        ph = self.settings.value("passcode_hash", "")
        if ph:
            dlg = PasscodeDialog(self, mode="unlock", expected_hash=ph, is_dark_mode=self.is_dark_mode)
            res = dlg.exec()
            if res == 100:
                self._factory_reset()
            elif res != QDialog.DialogCode.Accepted:
                import sys; sys.exit()

    def toggle_settings(self):
        ph = self.settings.value("passcode_hash", "")
        if ph:
            dlg = PasscodeDialog(self, mode="disable", expected_hash=ph, is_dark_mode=self.is_dark_mode)
            if dlg.exec() == QDialog.DialogCode.Accepted:
                self.settings.remove("passcode_hash")
        else:
            dlg = PasscodeDialog(self, mode="set", is_dark_mode=self.is_dark_mode)
            if dlg.exec() == QDialog.DialogCode.Accepted:
                hashed = hashlib.sha256(dlg.entered_code.encode()).hexdigest()
                self.settings.setValue("passcode_hash", hashed)

    def _factory_reset(self):
        path = self.db.db_path
        self.db.conn.close()
        try:
            os.remove(path)
        except Exception:
            pass
        self.settings.clear()
        self.db = NoteManager()
        self.refresh_notes_list()
        dlg = ConfirmDialog(
            self,
            title="App Reset",
            message="All data has been cleared successfully.",
            confirm_label="OK",
            danger=False,
            is_dark_mode=self.is_dark_mode
        )
        dlg.btn_cancel.setVisible(False)
        dlg.exec()