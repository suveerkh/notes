import hashlib

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QGridLayout, QFrame, QApplication, QWidget
)
from PyQt6.QtCore import Qt, QTimer


class ConfirmDialog(QDialog):
    """Inline-style confirmation dialog matching the app UI."""

    def __init__(self, parent=None, title="Are you sure?", message="",
                 confirm_label="Confirm", danger=True, is_dark_mode=True):
        super().__init__(parent)
        self.setWindowFlags(
            Qt.WindowType.Dialog |
            Qt.WindowType.CustomizeWindowHint |
            Qt.WindowType.WindowTitleHint |
            Qt.WindowType.FramelessWindowHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedWidth(360)

        bg      = "#1c1c1e" if is_dark_mode else "#ffffff"
        text    = "#f2f2f7" if is_dark_mode else "#1c1c1e"
        sub     = "#8e8e93"
        border  = "#38383a" if is_dark_mode else "#e5e5ea"
        btn_bg  = "#2c2c2e" if is_dark_mode else "#f2f2f7"
        danger_c = "#ff453a" if is_dark_mode else "#ff3b30"
        accent  = "#0a84ff" if is_dark_mode else "#007aff"

        self.setStyleSheet(f"""
            QDialog {{
                background: transparent;
            }}
            QWidget#Card {{
                background-color: {bg};
                border: 1px solid {border};
                border-radius: 14px;
            }}
            QLabel#Title {{
                color: {text};
                font-size: 15px;
                font-weight: 700;
                background: transparent;
            }}
            QLabel#Message {{
                color: {sub};
                font-size: 13px;
                background: transparent;
            }}
            QPushButton#CancelBtn {{
                background-color: {btn_bg};
                color: {text};
                border: none;
                border-radius: 9px;
                font-size: 13px;
                font-weight: 500;
                padding: 10px 0px;
            }}
            QPushButton#CancelBtn:hover {{
                background-color: {"#3a3a3c" if is_dark_mode else "#e5e5ea"};
            }}
            QPushButton#ConfirmBtn {{
                background-color: {danger_c if danger else accent};
                color: #ffffff;
                border: none;
                border-radius: 9px;
                font-size: 13px;
                font-weight: 600;
                padding: 10px 0px;
            }}
            QPushButton#ConfirmBtn:hover {{
                background-color: {"#ff6961" if danger else "#1a90ff"};
            }}
            QFrame#Divider {{
                background-color: {border};
            }}
        """)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        card = QWidget()
        card.setObjectName("Card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(24, 20, 24, 20)
        card_layout.setSpacing(12)

        lbl_title = QLabel(title)
        lbl_title.setObjectName("Title")
        lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(lbl_title)

        if message:
            lbl_msg = QLabel(message)
            lbl_msg.setObjectName("Message")
            lbl_msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_msg.setWordWrap(True)
            card_layout.addWidget(lbl_msg)

        card_layout.addSpacing(4)

        div = QFrame()
        div.setObjectName("Divider")
        div.setFrameShape(QFrame.Shape.HLine)
        div.setFixedHeight(1)
        card_layout.addWidget(div)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.setObjectName("CancelBtn")
        self.btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_cancel.clicked.connect(self.reject)

        self.btn_confirm = QPushButton(confirm_label)
        self.btn_confirm.setObjectName("ConfirmBtn")
        self.btn_confirm.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_confirm.clicked.connect(self.accept)

        btn_row.addWidget(self.btn_cancel)
        btn_row.addWidget(self.btn_confirm)
        card_layout.addLayout(btn_row)

        outer.addWidget(card)


class PasscodeDialog(QDialog):
    def __init__(self, parent=None, mode="unlock", expected_hash=None, is_dark_mode=True):
        super().__init__(parent)
        self.mode = mode
        self.expected_hash = expected_hash
        self.entered_code = ""

        self.setWindowTitle("Passcode")
        self.setWindowFlags(
            Qt.WindowType.Dialog |
            Qt.WindowType.CustomizeWindowHint |
            Qt.WindowType.WindowTitleHint
        )
        self.setFixedSize(320, 450)

        bg        = "#1c1c1e" if is_dark_mode else "#ffffff"
        text      = "#f2f2f7" if is_dark_mode else "#1c1c1e"
        btn_border = "#38383a" if is_dark_mode else "#e0e0e0"
        btn_hover  = "#2c2c2e" if is_dark_mode else "#f5f5f5"

        self.setStyleSheet(f"""
            QDialog {{ background-color: {bg}; color: {text}; }}
            QLabel {{ color: {text}; border: none; background: transparent; }}
            QPushButton {{
                background-color: transparent; color: {text};
                border: 1px solid {btn_border}; border-radius: 30px;
                font-size: 20px; font-weight: 500;
            }}
            QPushButton:hover {{ background-color: {btn_hover}; }}
            QPushButton#TextBtn {{
                background-color: transparent; font-size: 13px;
                border-radius: 6px; border: none; color: #0a84ff;
            }}
            QPushButton#TextBtn:hover {{ text-decoration: underline; }}
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)

        title_text = {
            "set":     "Set Passcode",
            "disable": "Enter Passcode to Disable",
        }.get(mode, "Enter Passcode")

        self.lbl_title = QLabel(title_text)
        self.lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_title.setStyleSheet("font-size: 17px; font-weight: 700;")
        layout.addWidget(self.lbl_title)

        dots_layout = QHBoxLayout()
        dots_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        dots_layout.setSpacing(16)
        self.dots = []
        for _ in range(4):
            dot = QLabel("○")
            dot.setStyleSheet("font-size: 22px;")
            dots_layout.addWidget(dot)
            self.dots.append(dot)
        layout.addLayout(dots_layout)

        grid = QGridLayout()
        grid.setSpacing(12)
        keys = [
            ('1',0,0),('2',0,1),('3',0,2),
            ('4',1,0),('5',1,1),('6',1,2),
            ('7',2,0),('8',2,1),('9',2,2),
            ('C',3,0),('0',3,1),('⌫',3,2),
        ]
        for k, r, c in keys:
            btn = QPushButton(k)
            btn.setFixedSize(64, 64)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            if k == 'C':
                btn.setStyleSheet(f"color: #ff453a; border: 1px solid {btn_border}; border-radius: 32px; font-size: 16px;")
                btn.clicked.connect(self.clear_code)
            elif k == '⌫':
                btn.setStyleSheet(f"border: 1px solid {btn_border}; border-radius: 32px; font-size: 18px;")
                btn.clicked.connect(self.backspace)
            else:
                btn.clicked.connect(lambda checked, val=k: self.add_digit(val))
            grid.addWidget(btn, r, c)
        layout.addLayout(grid)

        if mode == "unlock":
            self.btn_forgot = QPushButton("Forgot Passcode?")
            self.btn_forgot.setObjectName("TextBtn")
            self.btn_forgot.setCursor(Qt.CursorShape.PointingHandCursor)
            self.btn_forgot.clicked.connect(self.on_forgot)
            layout.addWidget(self.btn_forgot, alignment=Qt.AlignmentFlag.AlignCenter)

    def add_digit(self, digit):
        if len(self.entered_code) < 4:
            self.entered_code += digit
            self.update_dots()
            if len(self.entered_code) == 4:
                QTimer.singleShot(200, self.check_code)

    def backspace(self):
        self.entered_code = self.entered_code[:-1]
        self.update_dots()

    def clear_code(self):
        self.entered_code = ""
        self.update_dots()

    def update_dots(self):
        for i, dot in enumerate(self.dots):
            dot.setText("●" if i < len(self.entered_code) else "○")

    def check_code(self):
        if self.mode == "set":
            self.accept()
        else:
            hashed = hashlib.sha256(self.entered_code.encode()).hexdigest()
            if hashed == self.expected_hash:
                self.accept()
            else:
                self.lbl_title.setText("Incorrect Passcode")
                self.lbl_title.setStyleSheet("color: #ff453a; font-size: 17px; font-weight: 700;")
                QTimer.singleShot(1000, self.reset_ui)
                self.entered_code = ""
                self.update_dots()

    def reset_ui(self):
        title = "Enter Passcode to Disable" if self.mode == "disable" else "Enter Passcode"
        self.lbl_title.setText(title)
        self.lbl_title.setStyleSheet("font-size: 17px; font-weight: 700;")

    def on_forgot(self):
        dlg = ConfirmDialog(
            self,
            title="Reset App Data?",
            message="This will permanently delete all notes and cannot be undone.",
            confirm_label="Reset Everything",
            danger=True,
            is_dark_mode=True
        )
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self.done(100)