"""Tests for scripts/fetch-signs.sh.  Run: python3 -m unittest discover tests"""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "fetch-signs.sh"

SIGN = """---
title: "{title}"
slug: "{slug}"
status: "review"
---

# {title}

Text.
"""


class SignDates(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.src = root / "src"
        self.site = root / "site"
        self.site.mkdir()
        (self.src / "lab-signs").mkdir(parents=True)
        (self.src / "equipment").mkdir()
        (self.src / "equipment" / "old.md").write_text(SIGN.format(title="Old", slug="old"))
        self.git("init", "-q", "-b", "main")
        self.commit("old", "2024-01-02T12:00:00Z")
        self.commit("new", "2025-03-04T12:00:00Z")

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *args, env=None):
        subprocess.run(["git", "-C", str(self.src), *args], check=True, env=env)

    def commit(self, slug, date):
        (self.src / "lab-signs" / f"{slug}.md").write_text(SIGN.format(title=slug.title(), slug=slug))
        env = {
            **os.environ,
            "GIT_AUTHOR_DATE": date,
            "GIT_COMMITTER_DATE": date,
            "GIT_AUTHOR_NAME": "t",
            "GIT_AUTHOR_EMAIL": "t@example.com",
            "GIT_COMMITTER_NAME": "t",
            "GIT_COMMITTER_EMAIL": "t@example.com",
        }
        self.git("add", "-A", env=env)
        self.git("commit", "-q", "-m", slug, env=env)

    def fetch(self, **env):
        run = subprocess.run(
            ["bash", str(SCRIPT)],
            cwd=self.site,
            capture_output=True,
            text=True,
            env={**os.environ, **env},
        )
        self.assertEqual(run.returncode, 0, run.stderr)

    def updated(self, slug):
        text = (self.site / "src/content/docs/signs" / f"{slug}.md").read_text()
        return next(l for l in text.splitlines() if l.startswith("last_updated:"))

    def test_each_sign_dated_by_its_own_commit_when_cloned(self):
        self.fetch(SIGNS_URL=self.src.as_uri())
        self.assertEqual(self.updated("old"), 'last_updated: "2024-01-02"')
        self.assertEqual(self.updated("new"), 'last_updated: "2025-03-04"')

    def test_each_sign_dated_by_its_own_commit_from_a_checkout(self):
        self.fetch(SIGNS_SRC=str(self.src))
        self.assertEqual(self.updated("old"), 'last_updated: "2024-01-02"')
        self.assertEqual(self.updated("new"), 'last_updated: "2025-03-04"')


class PostersAndColours(unittest.TestCase):
    """The /join/ page and the theme read files fetch-signs.sh copies over."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.src = root / "src"
        self.site = root / "site"
        self.site.mkdir()
        (self.src / "lab-signs").mkdir(parents=True)
        (self.src / "lab-signs" / "sink.md").write_text(SIGN.format(title="Sink", slug="sink"))
        (self.src / "equipment").mkdir()
        (self.src / "equipment" / "sink.md").write_text(SIGN.format(title="Sink", slug="sink"))
        (self.src / "posters").mkdir()
        (self.src / "posters" / "sprout.md").write_text("---\ntitle: SPROUT\n---\n")
        (self.src / "posters" / "README.md").write_text("# Posters\n")
        (self.src / "branding" / "western").mkdir(parents=True)
        (self.src / "branding" / "western" / "western.css").write_text(":root { --western-purple: #4f2683; }\n")

    def tearDown(self):
        self.tmp.cleanup()

    def fetch(self):
        run = subprocess.run(
            ["bash", str(SCRIPT)],
            cwd=self.site,
            capture_output=True,
            text=True,
            env={**os.environ, "SIGNS_SRC": str(self.src)},
        )
        self.assertEqual(run.returncode, 0, run.stderr)

    def test_posters_are_copied_without_the_readme(self):
        self.fetch()
        copied = sorted(p.name for p in (self.site / "src/data/posters").iterdir())
        self.assertEqual(copied, ["sprout.md"])

    def test_western_colours_are_copied(self):
        self.fetch()
        css = (self.site / "src/styles/western.css").read_text()
        self.assertIn("--western-purple", css)


if __name__ == "__main__":
    unittest.main()
