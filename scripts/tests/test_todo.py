"""Exercise the shared to-do list CLI on lists in an ignored fixture folder."""

import datetime
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "todo.py"
FIXTURES = SCRIPT.parents[1] / "output" / "todo-tests"
TODAY = datetime.date.today().isoformat()


class TodoTest(unittest.TestCase):
    def setUp(self):
        FIXTURES.mkdir(parents=True, exist_ok=True)
        self.todo = Path(tempfile.mkdtemp(dir=FIXTURES)) / "todo.tsv"

    def run_todo(self, *args):
        return subprocess.run(
            [sys.executable, "-I", str(SCRIPT), "--file", str(self.todo), *args],
            capture_output=True, text=True,
        )

    def add(self, item, kind="delete"):
        return self.run_todo("add", "--project", "factory", "--kind", kind,
                             "--item", item, "--why", "a test", "--by", "fm-test")

    def rows(self):
        return [line.split("\t") for line in self.todo.read_text(encoding="utf-8").splitlines()]

    def test_first_add_writes_the_header(self):
        self.assertEqual(self.add("output/old/").returncode, 0)
        self.assertEqual(self.rows(), [
            ["date", "project", "kind", "item", "why", "by", "status"],
            [TODAY, "factory", "delete", "output/old/", "a test", "fm-test", "open"],
        ])

    def test_refuses_tabs_line_breaks_and_unknown_kinds(self):
        self.assertNotEqual(self.add("a\tb").returncode, 0)
        self.assertNotEqual(self.add("a\nb").returncode, 0)
        self.assertNotEqual(self.add("a\u2028b").returncode, 0)
        self.assertNotEqual(self.add("a\x0cb").returncode, 0)
        self.assertNotEqual(self.add("x", kind="soon").returncode, 0)
        self.assertFalse(self.todo.exists())

    def test_close_marks_only_that_line_done(self):
        self.add("one")
        self.add("two")
        self.assertEqual(self.run_todo("close", "3").returncode, 0)
        self.assertEqual([row[-1] for row in self.rows()], ["status", "open", f"done {TODAY}"])
        self.assertNotEqual(self.run_todo("close", "3").returncode, 0)
        self.assertNotEqual(self.run_todo("close", "1").returncode, 0)
        self.assertNotEqual(self.run_todo("close", "4").returncode, 0)

    def test_reopen_undoes_a_close(self):
        self.add("one")
        self.run_todo("close", "2")
        self.assertEqual(self.run_todo("reopen", "2").returncode, 0)
        self.assertEqual(self.rows()[1][-1], "open")
        self.assertNotEqual(self.run_todo("reopen", "2").returncode, 0)

    def test_parallel_adds_keep_every_line_and_one_header(self):
        threads = [threading.Thread(target=self.add, args=(f"item {n}",)) for n in range(12)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        rows = self.rows()
        self.assertEqual(rows[0][0], "date")
        self.assertEqual(sorted(row[3] for row in rows[1:]), sorted(f"item {n}" for n in range(12)))


if __name__ == "__main__":
    unittest.main()
