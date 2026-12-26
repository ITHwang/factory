"""Exercise the shared ledger CLI on ledgers in an ignored fixture folder."""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "ledger.py"
FIXTURES = SCRIPT.parents[1] / "output" / "ledger-tests"


class LedgerTest(unittest.TestCase):
    def setUp(self):
        FIXTURES.mkdir(parents=True, exist_ok=True)
        self.root = Path(tempfile.mkdtemp(dir=FIXTURES))

    def append(self, record, ledger="owner-todo"):
        text = record if isinstance(record, str) else json.dumps(record)
        return subprocess.run(
            [sys.executable, "-I", str(SCRIPT), "--root", str(self.root), "append", ledger, text],
            capture_output=True, text=True,
        )

    def files(self):
        return sorted(path for path in self.root.rglob("*") if path.is_file())

    def lines(self):
        (file,) = self.files()
        return file.read_text(encoding="utf-8").split("\n")[:-1]

    def test_appends_one_stamped_line_to_this_months_file(self):
        done = self.append({"event": "opened", "item": "output/old/"})
        self.assertEqual(done.returncode, 0, done.stderr)
        (file,) = self.files()
        (line,) = self.lines()
        record = json.loads(line)
        self.assertEqual(list(record), ["ts", "event", "item"])
        self.assertRegex(record["ts"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d$")
        self.assertEqual(file.relative_to(self.root).as_posix(), f"ledger/owner-todo/{record['ts'][:7]}.jsonl")
        self.assertEqual(done.stdout, f"ledger/owner-todo/{file.name} line 1\n")

    def test_never_rewrites_an_earlier_line(self):
        self.append({"event": "opened", "item": "one"})
        first = self.lines()[0]
        done = self.append({"event": "closed", "line": 1})
        self.assertTrue(done.stdout.endswith(" line 2\n"))
        self.assertEqual(self.lines()[0], first)
        self.assertEqual(len(self.lines()), 2)

    def test_each_ledger_has_its_own_folder(self):
        self.append({"event": "opened"})
        self.append({"event": "spawned"}, ledger="agent-lifecycle")
        folders = [file.parent.relative_to(self.root).as_posix() for file in self.files()]
        self.assertEqual(folders, ["ledger/agent-lifecycle", "ledger/owner-todo"])

    def test_refuses_what_is_not_one_json_object(self):
        for text in ("", "{", "[1]", '"text"', "7", "null", '{"a": NaN}', '{"a": 1e999}', '{"a": "\\ud800"}',
                     '{"a": 1} {"b": 2}', '{"ts": "2026-01-01"}'):
            with self.subTest(text=text):
                refused = self.append(text)
                self.assertNotEqual(refused.returncode, 0)
                self.assertTrue(refused.stderr.startswith("ledger.py: "), refused.stderr)
        self.assertEqual(self.files(), [])

    def test_refuses_a_ledger_outside_the_ledger_folder(self):
        for ledger in ("../elsewhere", "owner-todo/sub", ".hidden", "Owner", "9lives", ""):
            with self.subTest(ledger=ledger):
                self.assertNotEqual(self.append({"event": "opened"}, ledger=ledger).returncode, 0)
        self.assertEqual(self.files(), [])

    def test_keeps_text_readable_and_every_record_on_one_line(self):
        memo = "한 줄\n두 줄\u2028셋\u2029넷\u0085끝"
        self.assertEqual(self.append({"event": "opened", "memo": memo}).returncode, 0)
        (file,) = self.files()
        text = file.read_text(encoding="utf-8")
        self.assertEqual(len(text.splitlines()), 1)
        self.assertIn("한 줄", text)
        self.assertEqual(json.loads(text)["memo"], memo)

    def test_starts_a_new_line_after_a_file_that_lacks_its_last_line_break(self):
        self.append({"event": "opened"})
        (file,) = self.files()
        file.write_text('{"event":"edited by hand"}', encoding="utf-8")
        done = self.append({"event": "closed", "line": 1})
        self.assertTrue(done.stdout.endswith(" line 2\n"))
        self.assertEqual([json.loads(line)["event"] for line in self.lines()], ["edited by hand", "closed"])

    def test_a_copy_in_a_worktree_writes_into_the_main_checkout(self):
        main, worktree = self.root / "main", self.root / "worktree"
        (main / "scripts").mkdir(parents=True)
        shutil.copy(SCRIPT, main / "scripts" / "ledger.py")
        alone = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}

        def git(*args):
            subprocess.run(["git", "-C", str(main), *args], check=True, capture_output=True, env=alone)

        git("init", "--quiet")
        git("add", "scripts/ledger.py")
        git("-c", "user.name=test", "-c", "user.email=test@example.invalid", "commit", "--quiet", "-m", "fixture")
        git("worktree", "add", "--quiet", str(worktree))
        elsewhere = dict(os.environ, GIT_DIR=str(self.root / "another.git"))
        done = subprocess.run(
            [sys.executable, "-I", str(worktree / "scripts" / "ledger.py"), "append", "owner-todo", '{"event":"opened"}'],
            capture_output=True, text=True, env=elsewhere,
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(list((main / "ledger" / "owner-todo").glob("*.jsonl"))), 1)
        self.assertFalse((worktree / "ledger").exists())

    def test_parallel_appends_keep_every_line_and_number_each_once(self):
        printed = []

        def add(number):
            printed.append(self.append({"event": "opened", "item": f"item {number}"}).stdout)

        threads = [threading.Thread(target=add, args=(number,)) for number in range(12)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        items = sorted(json.loads(line)["item"] for line in self.lines())
        self.assertEqual(items, sorted(f"item {number}" for number in range(12)))
        numbers = sorted(int(re.search(r" line (\d+)\n$", text).group(1)) for text in printed)
        self.assertEqual(numbers, list(range(1, 13)))


if __name__ == "__main__":
    unittest.main()
