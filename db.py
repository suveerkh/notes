import os
import sqlite3
import datetime
import re
import string

from PyQt6.QtCore import QStandardPaths

TAGGING_BACKEND = None
try:
    import yake
    TAGGING_BACKEND = "yake"
except ImportError:
    pass


class NoteManager:
    def __init__(self, db_name="phantom_notes.db"):
        data_dir = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation)
        os.makedirs(data_dir, exist_ok=True)
        self.db_path = os.path.join(data_dir, db_name)
        self.conn = sqlite3.connect(self.db_path)
        self.create_table()

    def create_table(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT,
                tags TEXT,
                timestamp DATETIME
            )
        """)
        cursor.execute("PRAGMA table_info(notes)")
        columns = [info[1] for info in cursor.fetchall()]

        migrations = [
            ("edited_timestamp", "ALTER TABLE notes ADD COLUMN edited_timestamp DATETIME"),
            ("title",            "ALTER TABLE notes ADD COLUMN title TEXT"),
            ("is_pinned",        "ALTER TABLE notes ADD COLUMN is_pinned INTEGER DEFAULT 0"),
            ("is_deleted",       "ALTER TABLE notes ADD COLUMN is_deleted INTEGER DEFAULT 0"),
            ("deleted_timestamp","ALTER TABLE notes ADD COLUMN deleted_timestamp DATETIME"),
        ]
        for col, sql in migrations:
            if col not in columns:
                cursor.execute(sql)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attachments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                note_id INTEGER,
                file_path TEXT,
                file_name TEXT,
                FOREIGN KEY(note_id) REFERENCES notes(id)
            )
        """)
        self.conn.commit()

    # ── Notes CRUD ──────────────────────────────────────────────────────────

    def add_note(self, title, content):
        tags = self._generate_tags(title + " " + content)
        timestamp = datetime.datetime.now().isoformat()
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO notes (title, content, tags, timestamp) VALUES (?, ?, ?, ?)",
            (title, content, ", ".join(tags), timestamp)
        )
        self.conn.commit()
        return tags

    def update_note(self, note_id, title, content):
        tags = self._generate_tags(title + " " + content)
        edited_timestamp = datetime.datetime.now().isoformat()
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE notes SET title = ?, content = ?, tags = ?, edited_timestamp = ? WHERE id = ?",
            (title, content, ", ".join(tags), edited_timestamp, note_id)
        )
        self.conn.commit()

    def delete_note(self, note_id):
        cursor = self.conn.cursor()
        timestamp = datetime.datetime.now().isoformat()
        cursor.execute(
            "UPDATE notes SET is_deleted = 1, deleted_timestamp = ? WHERE id = ?",
            (timestamp, note_id)
        )
        self.conn.commit()

    def restore_note(self, note_id):
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE notes SET is_deleted = 0, deleted_timestamp = NULL WHERE id = ?",
            (note_id,)
        )
        self.conn.commit()

    def permanently_delete_note(self, note_id):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        cursor.execute("DELETE FROM attachments WHERE note_id = ?", (note_id,))
        self.conn.commit()

    def auto_cleanup_trash(self, days=28):
        cursor = self.conn.cursor()
        cutoff = (datetime.datetime.now() - datetime.timedelta(days=days)).isoformat()
        cursor.execute(
            "SELECT id FROM notes WHERE is_deleted = 1 AND deleted_timestamp IS NOT NULL AND deleted_timestamp <= ?",
            (cutoff,)
        )
        for (note_id,) in cursor.fetchall():
            self.permanently_delete_note(note_id)

    def set_pin_status(self, note_id, is_pinned):
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE notes SET is_pinned = ? WHERE id = ?",
            (1 if is_pinned else 0, note_id)
        )
        self.conn.commit()

    def get_notes(self, search_term="", deleted=False):
        cursor = self.conn.cursor()
        cols = "id, title, content, tags, timestamp, edited_timestamp, is_pinned"
        where_clauses = ["is_deleted = ?"]
        params = [1 if deleted else 0]

        if search_term:
            where_clauses.append("(title LIKE ? OR content LIKE ? OR tags LIKE ?)")
            term = f"%{search_term}%"
            params.extend([term, term, term])

        where_str = " AND ".join(where_clauses)
        sql = f"SELECT {cols} FROM notes WHERE {where_str} ORDER BY is_pinned DESC, timestamp DESC"
        cursor.execute(sql, params)
        return cursor.fetchall()

    # ── Attachments ─────────────────────────────────────────────────────────

    def add_attachment(self, note_id, file_path):
        file_name = os.path.basename(file_path)
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO attachments (note_id, file_path, file_name) VALUES (?, ?, ?)",
            (note_id, file_path, file_name)
        )
        self.conn.commit()

    def get_attachments(self, note_id):
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT id, file_path, file_name FROM attachments WHERE note_id = ?",
            (note_id,)
        )
        return cursor.fetchall()

    def delete_attachment(self, attachment_id):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM attachments WHERE id = ?", (attachment_id,))
        self.conn.commit()

    # ── Tagging + Context ────────────────────────────────────────────────────

    def _generate_tags(self, content):
        # Strip HTML and normalize whitespace
        clean_content = re.sub('<[^<]+?>', ' ', content)
        clean_content = re.sub(r'\s+', ' ', clean_content).strip()
        content_lower = clean_content.lower()

        # Don't tag empty or near-empty notes
        word_count = len(clean_content.split())
        if word_count < 4:
            return []

        tags = set()

        # Explicit #hashtags typed by user
        for tag in re.findall(r'#([a-zA-Z][a-zA-Z0-9_]+)', clean_content):
            tags.add(f"#{tag.lower()}")

        def has_keyword(keywords, text):
            pattern = r'\b(' + '|'.join(map(re.escape, keywords)) + r')\b'
            return re.search(pattern, text) is not None

        keyword_map = {
            "#code":     ["def ", "class ", "import ", "return ", "function", "var ", "let ",
                          "const ", "console.log", "printf", "public static", "if __name__"],
            "#school":   ["homework", "exam", "study", "lecture", "assignment", "thesis",
                          "professor", "quiz", "syllabus"],
            "#idea":     ["idea", "concept", "brainstorm", "what if", "proposal", "inspiration"],
            "#reminder": ["todo", "remember", "appointment", "deadline", "urgent", "schedule"],
            "#work":     ["report", "client", "presentation", "budget", "manager", "agenda"],
            "#journal":  ["today i", "i feel", "i felt", "feeling", "mood", "diary", "journal"],
            "#research": ["research", "study", "findings", "hypothesis", "experiment", "data"],
        }
        for tag, keywords in keyword_map.items():
            if has_keyword(keywords, content_lower):
                tags.add(tag)

        # Code pattern detection
        if "#code" not in tags and re.search(r'\w+\s*\([^)]*\)\s*[\{:]', clean_content):
            tags.add("#code")

        # Never fall back to #general — return empty if nothing matched
        return sorted(list(tags))

    def find_similar_context(self, current_text, current_note_id=None):
        """
        Phantom Recall: find a past note meaningfully overlapping with current content.
        Thresholds: 3+ meaningful words in current, 5+ in past note,
        2+ common words, 15%+ Jaccard similarity.
        """
        clean_current = re.sub('<[^<]+?>', '', current_text)
        clean_current = re.sub(r'\s+', ' ', clean_current).strip()

        words = clean_current.lower().split()
        stop_words = {
            'the','a','an','is','it','in','on','at','to','and','or','of','for',
            'with','this','that','was','are','be','as','by','from','not','but',
            'i','we','you','he','she','they','my','your','his','her','our','its',
            'so','do','did','has','have','had','will','can','just','me','him','us'
        }
        meaningful_words = set(
            w.strip(string.punctuation)
            for w in words
            if w.strip(string.punctuation) not in stop_words
            and len(w.strip(string.punctuation)) > 2
        )

        if len(meaningful_words) < 3:
            return None

        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT id, title, content, timestamp FROM notes "
            "WHERE is_deleted = 0 ORDER BY id DESC LIMIT 100"
        )
        best_match = None
        best_overlap = 0

        for note_id, title, content, timestamp in cursor.fetchall():
            if current_note_id and note_id == current_note_id:
                continue
            clean_note = re.sub(r'\s+', ' ', re.sub('<[^<]+?>', '', content)).strip()
            if not clean_note:
                continue

            note_words = set(
                w.strip(string.punctuation)
                for w in clean_note.lower().split()
                if w.strip(string.punctuation) not in stop_words
                and len(w.strip(string.punctuation)) > 2
            )
            if len(note_words) < 5:
                continue

            common = meaningful_words.intersection(note_words)
            union = meaningful_words.union(note_words)
            similarity = len(common) / len(union) if union else 0

            # Requires 2+ shared meaningful words AND 15% Jaccard similarity
            if len(common) >= 2 and similarity >= 0.15 and similarity > best_overlap:
                best_overlap = similarity
                dt = datetime.datetime.fromisoformat(timestamp)
                delta = datetime.datetime.now() - dt
                if delta.days == 0:
                    time_str = "earlier today"
                elif delta.days == 1:
                    time_str = "yesterday"
                elif delta.days < 7:
                    time_str = dt.strftime("%A")
                else:
                    time_str = dt.strftime("%b %d")
                best_match = {
                    "title": title if title else "Untitled",
                    "note_id": note_id,
                    "time": time_str,
                }

        return best_match