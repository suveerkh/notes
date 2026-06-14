def get_stylesheet(c: dict) -> str:
    return f"""
        * {{
            font-family: "Helvetica Neue", "Segoe UI", Arial, sans-serif;
            font-size: 13px;
            outline: none;
        }}

        QMainWindow, QWidget {{
            background-color: {c["bg"]};
            color: {c["text"]};
            border: none;
        }}

        QWidget#NavRail {{
            background-color: {c["nav"]};
            border-right: 1px solid {c["divider"]};
        }}
        QPushButton#NavBtn {{
            background: transparent;
            border: none;
            border-radius: 10px;
            color: {c["text_dim"]};
            padding: 0px;
        }}
        QPushButton#NavBtn:hover {{
            background-color: {c["hover"]};
            color: {c["text"]};
        }}
        QPushButton#NavBtn:checked {{
            background-color: {c["accent_subtle"]};
            color: {c["accent"]};
        }}
        QPushButton#NewBtn {{
            background-color: {c["accent"]};
            color: #ffffff;
            border: none;
            border-radius: 12px;
            font-size: 22px;
            font-weight: 200;
            padding: 0px;
        }}
        QPushButton#NewBtn:hover {{
            background-color: {c["accent_dark"]};
        }}
        QPushButton#NewBtn:pressed {{
            background-color: {c["accent_dark"]};
        }}
        QLabel#AppBrand {{
            color: {c["text_muted"]};
            font-size: 9px;
            font-weight: 600;
            letter-spacing: 0.8px;
            background: transparent;
        }}

        /* ════ LIST PANEL ════ */
        QWidget#ListPanel {{
            background-color: {c["list_bg"]};
            border-right: 1px solid {c["divider"]};
        }}
        QLabel#PanelTitle {{
            color: {c["text"]};
            font-size: 17px;
            font-weight: 700;
            background: transparent;
            letter-spacing: -0.3px;
            padding: 0px;
        }}
        QLineEdit#SearchBar {{
            background-color: {c["search_bg"]};
            color: {c["text"]};
            border: none;
            border-radius: 8px;
            padding: 6px 10px;
            font-size: 13px;
            selection-background-color: {c["accent"]};
        }}
        QLineEdit#SearchBar:focus {{
            background-color: {c["search_focus"]};
        }}
        QListWidget#NotesList {{
            background: transparent;
            border: none;
            outline: none;
            padding: 6px 8px 6px 8px;
        }}
        QListWidget#NotesList::item {{
            background: transparent;
            border-radius: 8px;
            margin: 0px;
            padding: 0px;
        }}
        QListWidget#NotesList::item:selected {{
            background-color: {c["selected"]};
        }}
        QListWidget#NotesList::item:hover:!selected {{
            background-color: {c["hover"]};
        }}

        /* Dim nav + list when editor is active */
        QWidget#NavRailDim {{
            background-color: {c["nav"]};
            border-right: 1px solid {c["divider"]};
            opacity: 0.5;
        }}
        QWidget#ListPanelDim {{
            background-color: {c["list_bg"]};
            border-right: 1px solid {c["divider"]};
            opacity: 0.5;
        }}

        /* Note card elevation on hover */
        QWidget#NoteCard:hover {{
            background-color: {c["hover"]};
        }}
        QLabel#EmptyStateLabel {{
            color: {c["text_muted"]};
            font-size: 13px;
            background: transparent;
        }}
        QLabel#FeedbackLabel {{
            color: {c["accent"]};
            font-size: 12px;
            background: transparent;
        }}

        /* ════ NOTE CARDS ════ */
        QLabel#CardTitle {{
            color: {c["text"]};
            font-size: 13px;
            font-weight: 600;
            background: transparent;
        }}
        QLabel#CardSnippet {{
            color: {c["text_dim"]};
            font-size: 12px;
            background: transparent;
        }}
        QLabel#CardTime {{
            color: {c["text_muted"]};
            font-size: 11px;
            background: transparent;
        }}
        QLabel#TagPill {{
            background-color: {c["tag_bg"]};
            color: {c["tag_text"]};
            border-radius: 8px;
            padding: 1px 7px;
            font-size: 11px;
        }}
        QPushButton#CardMenuBtn {{
            background: transparent;
            border: none;
            border-radius: 5px;
            color: {c["text_dim"]};
            font-size: 14px;
            padding: 0px;
        }}
        QPushButton#CardMenuBtn:hover {{
            background-color: {c["hover2"]};
            color: {c["text"]};
        }}

        /* ════ EDITOR PANEL ════ */
        QWidget#EditorBg {{
            background-color: {c["editor_bg"]};
        }}
        QWidget#EditorTopBar {{
            background-color: {c["editor_bg"]};
            border-bottom: 1px solid {c["divider"]};
        }}
        QLineEdit#NoteTitle {{
            background: transparent;
            border: none;
            color: {c["text"]};
            font-size: 24px;
            font-weight: 700;
            letter-spacing: -0.5px;
            padding: 0px;
            selection-background-color: {c["accent"]};
        }}
        QTextEdit#NoteBody {{
            background: transparent;
            border: none;
            color: {c["text"]};
            font-size: 14px;
            line-height: 1.7;
            padding: 0px;
            selection-background-color: {c["accent"]};
        }}
        QLabel#EditorMeta {{
            color: {c["text_muted"]};
            font-size: 11px;
            background: transparent;
        }}
        QPushButton#EditorActionBtn {{
            background: transparent;
            border: none;
            border-radius: 7px;
            color: {c["text_dim"]};
            font-size: 15px;
            padding: 4px 6px;
        }}
        QPushButton#EditorActionBtn:hover {{
            background-color: {c["hover"]};
            color: {c["text"]};
        }}

        /* ════ FORMAT TOOLBAR ════ */
        QWidget#FormatBar {{
            background-color: {c["toolbar_bg"]};
            border-top: 1px solid {c["divider"]};
            border-bottom: 1px solid {c["divider"]};
        }}
        QPushButton#FmtBtn {{
            background: transparent;
            border: none;
            border-radius: 6px;
            color: {c["text_dim"]};
            font-size: 13px;
            padding: 3px 9px;
            min-width: 28px;
        }}
        QPushButton#FmtBtn:hover {{
            background-color: {c["hover"]};
            color: {c["text"]};
        }}
        QPushButton#FmtBtn:checked {{
            background-color: {c["accent_subtle"]};
            color: {c["accent"]};
            font-weight: 600;
        }}
        QComboBox#SizeBox {{
            background: transparent;
            border: none;
            border-radius: 6px;
            color: {c["text_dim"]};
            font-size: 12px;
            padding: 2px 4px;
        }}
        QComboBox#SizeBox:hover {{
            background-color: {c["hover"]};
            color: {c["text"]};
        }}
        QComboBox#SizeBox::drop-down {{ border: none; width: 14px; }}
        QComboBox QAbstractItemView {{
            background-color: {c["panel"]};
            color: {c["text"]};
            border: 1px solid {c["divider"]};
            border-radius: 8px;
            selection-background-color: {c["accent"]};
            selection-color: #fff;
            outline: none;
        }}
        QFrame#FmtDivider {{
            background-color: {c["divider"]};
            max-width: 1px;
            margin: 4px 2px;
        }}

        /* ════ PHANTOM RECALL ════ */
        QWidget#RecallBanner {{
            background-color: {c["recall_bg"]};
            border-top: 1px solid {c["recall_border"]};
            border-bottom: 1px solid {c["recall_border"]};
        }}
        QLabel#RecallLabel {{
            color: {c["accent"]};
            font-size: 12px;
            font-weight: 500;
            background: transparent;
            padding: 6px 0px;
        }}
        QPushButton#RecallBtn {{
            background: transparent;
            border: none;
            color: {c["accent"]};
            font-size: 12px;
            font-weight: 600;
            padding: 2px 6px;
            border-radius: 4px;
        }}
        QPushButton#RecallBtn:hover {{
            background-color: {c["accent_subtle"]};
        }}
        QPushButton#RecallDismiss {{
            background: transparent;
            border: none;
            color: {c["text_muted"]};
            font-size: 14px;
            padding: 0px;
            border-radius: 4px;
        }}
        QPushButton#RecallDismiss:hover {{
            color: {c["text_dim"]};
        }}

        /* ════ EMPTY EDITOR ════ */
        QLabel#EditorEmptyTitle {{
            color: {c["text_muted"]};
            font-size: 22px;
            font-weight: 700;
            background: transparent;
            letter-spacing: -0.5px;
        }}
        QLabel#EditorEmptySubtitle {{
            color: {c["text_muted"]};
            font-size: 13px;
            background: transparent;
        }}
        QLabel#BrandWatermark {{
            color: {c["watermark"]};
            font-size: 10px;
            font-weight: 500;
            letter-spacing: 2px;
            background: transparent;
            opacity: 0.05;
        }}

        /* ════ ATTACHMENTS ════ */
        QWidget#AttachSection {{
            background-color: {c["attach_bg"]};
            border-top: 1px solid {c["divider"]};
        }}
        QLabel#AttachHeader {{
            color: {c["text_muted"]};
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 0.8px;
            background: transparent;
        }}
        QListWidget#AttachList {{
            background: transparent;
            border: none;
            outline: none;
        }}
        QListWidget#AttachList::item {{
            color: {c["text"]};
            padding: 2px 0px;
            background: transparent;
            border: none;
            border-radius: 4px;
        }}
        QListWidget#AttachList::item:selected {{
            background-color: {c["accent_subtle"]};
            color: {c["accent"]};
        }}
        QPushButton#AttachAddBtn {{
            background: transparent;
            border: 1px dashed {c["divider"]};
            border-radius: 7px;
            color: {c["text_muted"]};
            font-size: 12px;
            padding: 4px 10px;
        }}
        QPushButton#AttachAddBtn:hover {{
            border-color: {c["accent"]};
            color: {c["accent"]};
        }}
        QPushButton#AttachRemoveBtn {{
            background: transparent;
            border: none;
            color: {c["text_muted"]};
            font-size: 15px;
            padding: 0px;
            border-radius: 4px;
            min-width: 18px;
        }}
        QPushButton#AttachRemoveBtn:hover {{
            color: {c["danger"]};
        }}
        QWidget#AttachRow {{
            background: {c["hover"]};
            border-radius: 6px;
        }}
        QWidget#AttachRow:hover {{
            background: {c["selected"]};
        }}

        /* ════ MENUS ════ */
        QMenu {{
            background-color: {c["menu_bg"]};
            color: {c["text"]};
            border: 1px solid {c["divider"]};
            border-radius: 10px;
            padding: 5px;
        }}
        QMenu::item {{
            padding: 6px 18px;
            border-radius: 7px;
        }}
        QMenu::item:selected {{
            background-color: {c["accent"]};
            color: #ffffff;
        }}
        QMenu::separator {{
            height: 1px;
            background: {c["divider"]};
            margin: 4px 6px;
        }}

        /* ════ SCROLLBARS ════ */
        QScrollBar:vertical {{
            background: transparent;
            width: 6px;
            margin: 0px;
        }}
        QScrollBar::handle:vertical {{
            background: {c["scroll_handle"]};
            border-radius: 3px;
            min-height: 24px;
        }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
            background: transparent;
        }}
    """


DARK_COLORS = {
    "bg":            "#1c1c1e",
    "nav":           "#141416",
    "list_bg":       "#1c1c1e",
    "editor_bg":     "#242426",
    "panel":         "#2c2c2e",
    "menu_bg":       "#2c2c2e",
    "toolbar_bg":    "#1e1e20",
    "attach_bg":     "#1e1e20",
    "search_bg":     "#2c2c2e",
    "search_focus":  "#3a3a3c",
    "text":          "#f2f2f7",
    "text_dim":      "#8e8e93",
    "text_muted":    "#48484a",
    "watermark":     "#2c2c2e",
    "accent":        "#0a84ff",
    "accent_dark":   "#0070e0",
    "accent_subtle": "#0a84ff1a",
    "tag_bg":        "#2c2c2e",
    "tag_text":      "#636366",
    "divider":       "#2c2c2e",
    "hover":         "#2c2c2e",
    "hover2":        "#3a3a3c",
    "selected":      "#3a3a3c",
    "scroll_handle": "#3a3a3c",
    "recall_bg":     "#0a84ff0d",
    "recall_border": "#0a84ff22",
    "watermark":     "#3a3a3c",
    "danger":        "#ff453a",
}

LIGHT_COLORS = {
    "bg":            "#f0f0f5",
    "nav":           "#e2e2e8",
    "list_bg":       "#f0f0f5",
    "editor_bg":     "#ffffff",
    "panel":         "#ffffff",
    "menu_bg":       "#ffffff",
    "toolbar_bg":    "#f5f5f8",
    "attach_bg":     "#f5f5f8",
    "search_bg":     "#dcdce2",
    "search_focus":  "#d0d0d8",
    "text":          "#111111",
    "text_dim":      "#555558",
    "text_muted":    "#9999a0",
    "watermark":     "#d8d8de",
    "accent":        "#007aff",
    "accent_dark":   "#0062cc",
    "accent_subtle": "#007aff18",
    "tag_bg":        "#dcdce2",
    "tag_text":      "#666670",
    "divider":       "#d8d8de",
    "hover":         "#e2e2e8",
    "hover2":        "#d0d0d8",
    "selected":      "#d0e4ff",
    "scroll_handle": "#c0c0c8",
    "recall_bg":     "#007aff0a",
    "recall_border": "#007aff20",
    "watermark":     "#c0c0c8",
    "danger":        "#ff3b30",
}