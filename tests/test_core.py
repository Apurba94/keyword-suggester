import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout

from keyword_suggester.cli import main
from keyword_suggester.core import candidates, rake_scores, suggest, tfidf_scores

TEXT = """# Graph Neural Networks for Drug Discovery

Graph neural networks have transformed molecular property prediction. We apply graph neural networks
to drug discovery, focusing on molecular property prediction and binding affinity estimation.
Binding affinity estimation is difficult. Our message passing architecture improves binding affinity
estimation on three benchmarks \\cite{smith2020}. Message passing is efficient.
"""


class CandidateTests(unittest.TestCase):
    def test_split_on_stopwords_and_punctuation(self):
        self.assertEqual(candidates("We apply graph neural networks to drug discovery."),
                         ["apply graph neural networks", "drug discovery"])

    def test_latex_cleaned_and_numbers_dropped(self):
        c = candidates("deep learning \\cite{key2020} on 2024 data $x^2$ models")
        self.assertNotIn("key2020", " ".join(c))
        self.assertEqual(c, ["deep learning", "models"])

    def test_rake_prefers_multiword_phrases(self):
        s = rake_scores(["binding affinity estimation", "binding affinity estimation", "difficult"])
        self.assertGreater(s["binding affinity estimation"], s["difficult"])


class SuggestTests(unittest.TestCase):
    def test_top_keywords(self):
        top = [p for p, _ in suggest(TEXT, 4)]
        self.assertIn("binding affinity estimation", top)
        self.assertIn("molecular property prediction", top)

    def test_exclude_title_and_dedup(self):
        top = [p for p, _ in suggest(TEXT, 10, exclude_title="Graph Neural Networks for Drug Discovery")]
        self.assertNotIn("graph neural networks", top)
        self.assertNotIn("drug discovery", top)
        self.assertEqual(len(top), len(set(top)))

    def test_background_downweights_common_words(self):
        tf = tfidf_scores(candidates(TEXT), ["message passing everywhere", "message passing again"])
        self.assertLess(tf["message"], tf["affinity"])

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "paper.md")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(TEXT)
            with redirect_stdout(io.StringIO()) as buf:
                main([p, "-n", "3", "--exclude-title"])
            self.assertIn("Keywords: ", buf.getvalue())
            self.assertNotIn("drug discovery;", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
