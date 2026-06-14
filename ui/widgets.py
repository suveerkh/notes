from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QListWidget, QMenu, QTextEdit
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QTextCursor, QTextCharFormat, QFont, QPainter, QColor


class CheckableTextEdit(QTextEdit):
    def paintEvent(self, event):
        super().paintEvent(event)
        placeholder = getattr(self, '_placeholder_text', self.placeholderText())
        if (placeholder
                and not self.hasFocus()
                and (self.document().isEmpty() or self.toPlainText().strip() == "")):
            painter = QPainter(self.viewport())
            painter.setPen(QColor("#8e8e93"))
            margin = int(self.document().documentMargin())
            top_offset = int(self.document().documentMargin()) + 4
            rect = self.viewport().rect().adjusted(margin, top_offset, -margin, 0)
            painter.drawText(rect, Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft,
                             placeholder)

    def mousePressEvent(self, event):
        cursor = self.cursorForPosition(event.position().toPoint())
        cursor.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.KeepAnchor)
        right_char = cursor.selectedText()
        cursor = self.cursorForPosition(event.position().toPoint())
        cursor.movePosition(QTextCursor.MoveOperation.Left, QTextCursor.MoveMode.KeepAnchor)
        left_char = cursor.selectedText()

        target_cursor = None
        new_char = ""
        if right_char in ["☐", "☑"]:
            target_cursor = self.cursorForPosition(event.position().toPoint())
            target_cursor.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.KeepAnchor)
            new_char = "☑" if right_char == "☐" else "☐"
        elif left_char in ["☐", "☑"]:
            target_cursor = self.cursorForPosition(event.position().toPoint())
            target_cursor.movePosition(QTextCursor.MoveOperation.Left, QTextCursor.MoveMode.KeepAnchor)
            new_char = "☑" if left_char == "☐" else "☐"

        if target_cursor:
            # Get current block's font size before any changes
            block_cursor = QTextCursor(target_cursor)
            block_cursor.select(QTextCursor.SelectionType.BlockUnderCursor)
            existing_fmt = block_cursor.charFormat()
            current_size = existing_fmt.fontPointSize()
            if current_size <= 0:
                current_size = 14  # fallback default

            target_cursor.insertText(new_char)

            # Apply strikethrough to whole line, preserving font size
            lc = QTextCursor(target_cursor)
            lc.select(QTextCursor.SelectionType.BlockUnderCursor)
            fmt = QTextCharFormat()
            fmt.setFontStrikeOut(new_char == "☑")
            fmt.setFontPointSize(current_size)
            lc.mergeCharFormat(fmt)
            return
        super().mousePressEvent(event)


class TransientListWidget(QListWidget):
    def focusOutEvent(self, event):
        self.clearSelection()
        super().focusOutEvent(event)

    def mousePressEvent(self, event):
        if not self.itemAt(event.position().toPoint()):
            self.clearSelection()
        super().mousePressEvent(event)


class NoteWidget(QWidget):
    def __init__(self, note_id, title, snippet, tags, time_str, is_pinned, main_window):
        super().__init__()
        self.note_id = note_id
        self.is_pinned = is_pinned
        self.main_window = main_window

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(2)

        # Row 1: title + time + menu
        top = QHBoxLayout()
        top.setSpacing(6)
        top.setContentsMargins(0, 0, 0, 0)

        if is_pinned:
            from PyQt6.QtWidgets import QApplication
            style = QApplication.style()
            pin_icon = style.standardIcon(style.StandardPixmap.SP_CommandLink)
            pin = QLabel()
            pin.setPixmap(pin_icon.pixmap(12, 12))
            pin.setObjectName("CardTime")
            pin.setFixedWidth(16)
            top.addWidget(pin)

        lbl_title = QLabel(title if title else "Untitled")
        lbl_title.setObjectName("CardTitle")

        lbl_time = QLabel(time_str)
        lbl_time.setObjectName("CardTime")

        self.btn_menu = QPushButton("···")
        self.btn_menu.setObjectName("CardMenuBtn")
        self.btn_menu.setFixedSize(22, 22)
        self.btn_menu.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_menu.clicked.connect(self.show_menu)
        self.btn_menu.setVisible(False)

        top.addWidget(lbl_title, stretch=1)
        top.addWidget(lbl_time)
        top.addWidget(self.btn_menu)
        layout.addLayout(top)

        # Row 2: snippet
        if snippet and snippet.strip():
            lbl_snippet = QLabel(snippet)
            lbl_snippet.setObjectName("CardSnippet")
            lbl_snippet.setWordWrap(False)
            layout.addWidget(lbl_snippet)

        # Row 3: tag pills
        if tags and tags.strip():
            tags_row = QHBoxLayout()
            tags_row.setSpacing(4)
            tags_row.setContentsMargins(0, 3, 0, 0)
            shown = 0
            for tag in tags.split(","):
                tag = tag.strip()
                if tag and shown < 3:
                    pill = QLabel(tag)
                    pill.setObjectName("TagPill")
                    tags_row.addWidget(pill)
                    shown += 1
            tags_row.addStretch()
            layout.addLayout(tags_row)

    def enterEvent(self, event):
        self.btn_menu.setVisible(True)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.btn_menu.setVisible(False)
        super().leaveEvent(event)

    def show_menu(self):
        menu = QMenu(self)
        open_action  = menu.addAction("Open")
        pin_action   = menu.addAction("Unpin" if self.is_pinned else "Pin")
        menu.addSeparator()

        if self.main_window.is_trash_mode:
            restore_action = menu.addAction("Restore")
            delete_action  = menu.addAction("Delete Permanently")
        else:
            restore_action = None
            delete_action  = menu.addAction("Move to Trash")

        action = menu.exec(self.btn_menu.mapToGlobal(self.btn_menu.rect().bottomRight()))

        if action == open_action:
            self.main_window.open_editor(self.note_id)
        elif action == pin_action:
            self.main_window.toggle_pin(self.note_id, not self.is_pinned)
        elif action == delete_action:
            self.main_window.request_delete(self.note_id)
        elif restore_action and action == restore_action:
            self.main_window.restore_note(self.note_id)