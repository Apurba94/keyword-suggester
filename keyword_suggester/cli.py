"""Command-line interface for keyword-suggester."""
import argparse
import glob
import json
import re

from .core import suggest


def main(argv=None):
    ap = argparse.ArgumentParser(prog="keyword-suggester", description="Suggest keywords for a manuscript.")
    ap.add_argument("file", help="manuscript (.tex/.md/.txt)")
    ap.add_argument("-n", type=int, default=8)
    ap.add_argument("--background", help="glob of background texts, e.g. 'corpus/*.txt', for TF-IDF weighting")
    ap.add_argument("--exclude-title", action="store_true", help="drop phrases already in the title")
    ap.add_argument("--max-words", type=int, default=3)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    with open(args.file, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    bg = []
    for p in sorted(glob.glob(args.background)) if args.background else []:
        with open(p, encoding="utf-8", errors="replace") as fh:
            bg.append(fh.read())
    title = None
    if args.exclude_title:
        m = re.search(r"\\title\{([^}]*)\}|^#\s+(.+)$", text, re.M)
        title = (m.group(1) or m.group(2)) if m else text.strip().split("\n")[0]
    res = suggest(text, args.n, bg, title, args.max_words)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        for p, s in res:
            print("%-40s %.2f" % (p, s))
        print("\nKeywords: " + "; ".join(p for p, _ in res))
    return 0
