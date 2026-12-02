import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "agent" / "scripts" / "paper_text.py"


def load(papers: Path, out: Path):
    os.environ["HJA_PAPERS_DIR"] = str(papers)
    os.environ["HJA_PAPERS_OUT"] = str(out)
    spec = importlib.util.spec_from_file_location("paper_text", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class PaperTextTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.papers, self.out = root / "papers", root / "out"
        src = self.papers / "fl-unlearning"
        (src / "sections").mkdir(parents=True)
        (src / "figures").mkdir()
        (src / "main.tex").write_text(
            "\\documentclass{article}\n\\begin{document}\n% a comment\n"
            "\\input{sections/method}\n\\end{document}\n"
        )
        (src / "sections" / "method.tex").write_text("We prove convergence of the method.\n")
        (src / "figures" / "plot.pdf").write_bytes(b"%PDF-1.4 figure")
        (self.papers / "notes.md").write_text("# Paper in markdown\nContent here.\n")
        (self.papers / "README.md").write_text("ignore me")
        self.mod = load(self.papers, self.out)

    def tearDown(self):
        self.tmp.cleanup()

    def test_finds_tex_tree_and_markdown_only(self):
        found = self.mod.find_papers(self.papers)
        self.assertEqual(set(found), {"fl-unlearning", "notes"})

    def test_inlines_inputs_and_strips_comments(self):
        text = self.mod.inline_tex(self.papers / "fl-unlearning" / "main.tex")
        self.assertIn("We prove convergence", text)
        self.assertNotIn("a comment", text)

    def test_dehyphenate(self):
        self.assertEqual(self.mod.dehyphenate("pri-\nvacy"), "privacy")

    def test_pending_until_digest_done(self):
        pending = self.mod.scan()
        self.assertEqual(set(pending), {"fl-unlearning", "notes"})
        self.assertEqual(self.mod.mark_done("notes"), 1)  # no digest yet
        (self.out / "digests" / "notes.md").write_text("x" * 1000)
        self.assertEqual(self.mod.mark_done("notes"), 0)
        self.assertEqual(self.mod.scan(), ["fl-unlearning"])
        (self.papers / "notes.md").write_text("# Changed\nNew content.\n")
        self.assertIn("notes", self.mod.scan())

    def test_changed_input_file_makes_tex_paper_stale(self):
        self.mod.scan()
        (self.out / "digests" / "fl-unlearning.md").write_text("x" * 1000)
        self.mod.mark_done("fl-unlearning")
        self.assertNotIn("fl-unlearning", self.mod.scan())
        (self.papers / "fl-unlearning" / "sections" / "method.tex").write_text("New result.\n")
        self.assertIn("fl-unlearning", self.mod.scan())


if __name__ == "__main__":
    unittest.main()
