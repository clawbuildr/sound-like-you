#!/usr/bin/env python3
"""Checks for the skill and its script. All companies and figures are made up.

usage: python3 -m unittest discover tests
"""
from __future__ import annotations

import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from typing import Any, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
SIGNS = ROOT / "scripts/find_signs.py"


def run(script: Path, *args: Any) -> Tuple[int, str]:
    """Run a script the way a user's Claude would."""
    p = subprocess.run([sys.executable, str(script), *map(str, args)], capture_output=True, text=True, encoding="utf-8")
    if "Traceback" in p.stderr:
        raise AssertionError(p.stderr)
    return p.returncode, p.stdout


class Base(unittest.TestCase):
    """A clean folder per test."""

    def setUp(self) -> None:
        self._dir = tempfile.TemporaryDirectory()
        self.dir = Path(self._dir.name)

    def tearDown(self) -> None:
        self._dir.cleanup()

    def put(self, name: str, text: str, encoding: str = "utf-8") -> Path:
        """Write a file into the test folder."""
        p = self.dir / name
        p.write_bytes(text.encode(encoding))
        return p


class FindSigns(Base):
    """sound-like-you"""

    def signs(self, text: str, *own: str) -> List[str]:
        """Names of the signs found."""
        args: List[Any] = [self.put("t.txt", text)]
        if own:
            args += ["--samples", *[self.put(f"o{i}.txt", s) for i, s in enumerate(own)]]
        code, out = run(SIGNS, *args, "--json")
        self.assertEqual(code, 0, out)
        return [h["sign"] for h in json.loads(out)["hits"]]

    def test_the_known_signs(self) -> None:
        for text, sign in (
            ("Let's delve into your new kitchen.", "stock word"), ("This call serves as a first step.", "puffed-up 'is'"),
            ("It's not just a room, it's a statement.", "not this, but that"), ("This isn\u2019t a kitchen. It\u2019s a home.", "not this, but that"),
            ("We are fast, friendly and reliable.", "everything in threes"), ("We measure twice, ensuring a good fit.", "-ing tail"),
            ("Experts agree on this.", "nameless experts"), ("It's important to note that we close at five.", "false lead-in"),
            ("I hope this helps.", "chatbot leftovers"), ("Kind regards, [Your Name]", "blank left open"), ("This is **bold** text.", "markup left in"),
            ("We came \u2014 late.", "long dash"), ("Despite these challenges, we grow.", "challenges, then a happy end"),
        ):
            self.assertIn(sign, self.signs(text), text)

    def test_plain_text_is_left_alone(self) -> None:
        self.assertEqual(self.signs("Hi Sam, the worktop is here. Can we fit it on Tuesday? It takes about three hours. We need the sink gone."), [])
        self.assertEqual(self.signs("That is not a problem. We can move it."), [])

    def test_own_words_are_not_marked(self) -> None:
        self.assertIn("stock word", self.signs("A robust table."))
        self.assertNotIn("stock word", self.signs("A robust table.", "We build robust stuff."))

    def test_lists_names_and_own_dashes(self) -> None:
        for fine in ("Overall width is 60 cm.", "Dear Anna, Joe and Sam", "We need 2 doors, 3 drawers and 1 sink.", "Additionally we bring the tap."):
            self.assertEqual(self.signs(fine), [], fine)
        self.assertEqual(self.signs("We came \u2014 late.", "I called \u2014 twice."), [])
        self.assertEqual(self.signs("\u0417\u0434\u0440\u0430\u0432\u0441\u0442\u0432\u0443\u0439\u0442\u0435"), [])

    def test_empty_and_missing(self) -> None:
        self.assertEqual(run(SIGNS, self.put("e.txt", "  \n"))[0], 2)
        self.assertEqual(run(SIGNS, self.dir / "none.txt")[0], 2)


class Repo(unittest.TestCase):
    """The repository itself."""

    def test_skill_file_follows_the_upload_rules(self) -> None:
        body = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        head = body.split("---\n")[1]
        self.assertEqual(re.search(r"^name: (.+)$", head, re.M).group(1), "sound-like-you")
        text = re.search(r"^description: (.+)$", head, re.M).group(1)
        self.assertLessEqual(len(text), 1024)
        self.assertNotRegex(text, r"[<>]")
        for link in re.findall(r"\]\((references/[^)]+)\)", body):
            self.assertTrue((ROOT / link).exists(), link)

    def test_downloads_match_the_skill(self) -> None:
        sys.path.insert(0, str(ROOT / "tools"))
        import package  # noqa: PLC0415

        with zipfile.ZipFile(io.BytesIO(package.pack())) as z:
            want = {n: z.read(n) for n in z.namelist()}
        self.assertIn("sound-like-you/SKILL.md", want)
        for ending in ("zip", "skill"):
            with zipfile.ZipFile(ROOT / f"sound-like-you.{ending}") as z:
                self.assertEqual({n: z.read(n) for n in z.namelist()}, want)


if __name__ == "__main__":
    unittest.main()
