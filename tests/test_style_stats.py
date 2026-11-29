"""Offline tests for agent/scripts/style_stats.py."""
import importlib.util
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "style_stats", Path(__file__).resolve().parents[1] / "agent" / "scripts" / "style_stats.py")
style = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(style)

SAMPLE = """Dear Professor Smith,

I am writing because your group's recent work on membership inference overlaps closely with mine. We analysed
leakage in federated learning and showed that targeted overfitting can be detected. I believe this could be useful.

My background is in privacy-preserving machine learning; it was shaped by four years at a national lab. I would
welcome the chance to discuss a visit. Could we talk next month?

Best regards,
A. Researcher
"""


class StyleStatsTests(unittest.TestCase):
    def setUp(self):
        self.stats = style.analyse({"letter.md": style.strip_markdown(SAMPLE)})

    def test_counts(self):
        self.assertGreater(self.stats["words"], 50)
        self.assertGreaterEqual(self.stats["sentences"], 5)
        self.assertEqual(self.stats["questions"], 1)

    def test_markers(self):
        self.assertIn("i believe", self.stats["hedges"])
        self.assertGreater(self.stats["british"], 0)  # "analysed"
        self.assertGreater(self.stats["semicolons"], 0)

    def test_strip_latex(self):
        text = style.strip_latex(r"We study \emph{privacy} in FL~\cite{x}. % comment" "\n" r"\section{Intro}")
        self.assertIn("privacy", text)
        self.assertNotIn("cite", text)
        self.assertNotIn("comment", text)

    def test_render_warns_on_small_samples(self):
        report = style.render(self.stats, ["letter.md"], ["old.pdf"])
        self.assertIn("Warning: only", report)
        self.assertIn("old.pdf", report)


if __name__ == "__main__":
    unittest.main()
