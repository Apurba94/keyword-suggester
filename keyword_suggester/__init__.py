"""Suggest submission keywords from a manuscript."""
from .core import candidates, rake_scores, tfidf_scores, suggest

__version__ = "0.1.0"
__all__ = ["candidates", "rake_scores", "tfidf_scores", "suggest"]
