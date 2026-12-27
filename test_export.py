import contextlib
import io
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

import antigravity_export as app


def field(key, data):
    assert len(data) < 128
    tag = 8 * key + 2
    return bytes([tag] if tag < 128 else [tag % 128 + 128, tag // 128]) + bytes([len(data)]) + data


class ExportTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.output = self.home / "out"
        self.bundle = self.output / "abc"
        self.root = self.home / "conversations"
        self.root.mkdir()
        db = sqlite3.connect(self.root / "abc.db")
        self.addCleanup(db.close)
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("CREATE TABLE steps(idx, step_type, step_payload)")
        call = field(2, b"read_file") + field(3, b"private-args")
        db.executemany("INSERT INTO steps VALUES(?,?,?)", [
            (0, 14, field(19, field(2, "=中文<script>".encode()))),
            (1, 15, field(20, field(7, call) + field(3, b"private-thought"))),
            (2, 15, field(20, field(1, b"draft") + field(8, b"final"))),
            (3, 14, field(19, field(3, field(1, b"next")))),
        ])
        db.commit()

    def export(self, *args):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return app.main(["export", "all", "--home", str(self.home), "-o", str(self.output), *args])

    def test_defaults(self):
        self.assertEqual(self.export(), 0)
        self.assertEqual({p.name for p in self.bundle.iterdir()},
                         {"session." + f for f in app.FORMATS} | {"metadata.json", "transcript.jsonl"})
        for file in self.bundle.iterdir():
            self.assertNotIn("private-", file.read_text(encoding="utf-8"))
        html = (self.bundle / "session.html").read_text(encoding="utf-8")
        self.assertIn("中文&lt;script&gt;", html)
        self.assertNotIn("<script", html)
        self.assertIn("'=中文", (self.bundle / "session.csv").read_text(encoding="utf-8"))
        self.assertEqual(self.export(), 1)

    def test_opt_in(self):
        (self.root / "old.pb").write_bytes(b"opaque")
        brain = self.home / "brain/abc"
        brain.mkdir(parents=True)
        (brain / "task.md").write_text("plan")
        self.assertEqual(self.export("--raw", "--tools", "--artifacts", "--formats", "json"), 0)
        self.assertEqual((self.output / "old/old.pb").read_bytes(), b"opaque")
        self.assertEqual((self.bundle / "assets/task.md").read_text(), "plan")
        self.assertFalse((self.bundle / "session.html").exists())
        rows = json.loads((self.bundle / "session.json").read_text(encoding="utf-8"))["messages"]
        self.assertIn("private-args", rows[1]["text"])
        self.assertEqual(rows[2]["text"], "final")
        with contextlib.closing(app.connect(self.bundle / "abc.db")) as db:
            self.assertEqual(len(list(app.messages(db))), 3)

    def test_seed(self):
        self.assertEqual(self.export(), 0)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            app.seed(self.bundle, 1)
        self.assertIn("next", out.getvalue())
        self.assertNotIn("final", out.getvalue())

    def test_selection(self):
        paths = [Path("abc.db"), Path("abd.db")]
        self.assertEqual(app.select(paths, "latest"), paths[:1])
        self.assertEqual(app.select(paths, "abd"), paths[1:])
        with self.assertRaises(ValueError):
            app.select(paths, "a")

    def test_corrupt(self):
        for data in (b"\x80", b"\x12\x08x", b"\x00"):
            with self.assertRaises(ValueError):
                list(app.fields(data))
        (self.root / "bad.db").write_bytes(b"invalid")
        self.assertEqual(self.export(), 1)
        self.assertFalse((self.output / "bad").exists())
        self.assertTrue(self.bundle.exists())
