"""RAKE-style candidate phrases combined with optional TF-IDF against a background corpus."""
import math
import re
from collections import Counter

STOPWORDS = set("""a about above after again against all also although am among an and any are as at be because
been before being below between both but by can could did do does doing down during each either et al few for
from further had has have having he her here hers herself him himself his how however i if in into is it its
itself just may me might more most must my myself no nor not now of off on once only or other our ours ourselves
out over own per same she should since so some such than that the their theirs them themselves then there
these they this those through thus to too under until up upon us use used using very via was we were what when
where which while who whom why will with within without would yet you your yours study paper results result
show shows shown propose proposed approach method methods new novel based two three one first second however
furthermore moreover therefore significant significantly respectively table figure fig data analysis work
present presents presented different various several many much well high higher low lower large small also
can could e g i e""".split())
_SPLIT = re.compile(r"[^A-Za-z0-9\-\s]|\s-\s|\n")


def clean(text):
    text = re.sub(r"(?<!\\)%.*", " ", text)
    text = re.sub(r"\\(?:cite\w*|ref|label|url|eqref)\s*(?:\[[^\]]*\])?\{[^}]*\}", " . ", text)
    text = re.sub(r"\$[^$]*\$", " . ", text)
    text = re.sub(r"\\[a-zA-Z]+\*?", " ", text)
    text = re.sub(r"https?://\S+", " . ", text)
    return text.replace("{", " ").replace("}", " ")


def candidates(text, max_words=4):
    """Phrases between stopwords/punctuation, lowercased, 1..max_words words, not purely numeric."""
    out = []
    for chunk in _SPLIT.split(clean(text)):
        phrase = []
        for w in chunk.split():
            lw = w.lower().strip("-")
            if not lw or lw in STOPWORDS or lw.isdigit() or len(lw) < 2:
                if phrase:
                    out.append(" ".join(phrase))
                phrase = []
            else:
                phrase.append(lw)
        if phrase:
            out.append(" ".join(phrase))
    return [p for p in out if 1 <= len(p.split()) <= max_words]


def rake_scores(cands):
    """RAKE: word score = degree / frequency; phrase score = sum of word scores, times sqrt(frequency)."""
    freq, degree = Counter(), Counter()
    for p in cands:
        ws = p.split()
        for w in ws:
            freq[w] += 1
            degree[w] += len(ws)
    pc = Counter(cands)
    return {p: sum(degree[w] / freq[w] for w in p.split()) * math.sqrt(n) for p, n in pc.items()}


def tfidf_scores(cands, background_docs):
    """TF-IDF of words in the manuscript vs a list of background texts (other papers in your field)."""
    tf = Counter(w for p in cands for w in p.split())
    n = len(background_docs) + 1
    df = Counter()
    for doc in background_docs:
        df.update(set(w for p in candidates(doc) for w in p.split()))
    total = sum(tf.values()) or 1
    return {w: (c / total) * math.log(n / (1 + df[w])) for w, c in tf.items()}


def _stem(w):
    return re.sub(r"(ies|es|s|ing|ed)$", "", w)


def suggest(text, n=8, background_docs=(), exclude_title=None, max_words=3, min_freq=1):
    """Return [(phrase, score)] best first.

    Near-duplicates (same stems, or a phrase contained in a better phrase) are removed. If
    exclude_title is given, phrases fully contained in the title are dropped, as many journals
    require keywords that add to the title.
    """
    cands = candidates(text, max_words)
    counts = Counter(cands)
    scores = rake_scores(cands)
    if background_docs:
        tfidf = tfidf_scores(cands, background_docs)
        mx = max(tfidf.values()) or 1
        scores = {p: s * (0.2 + sum(max(tfidf.get(w, 0), 0) for w in p.split()) / mx) for p, s in scores.items()}
    title = " " + " ".join(candidates(exclude_title or "", 10)) + " "
    ranked = sorted(((p, s) for p, s in scores.items() if counts[p] >= min_freq), key=lambda x: (-x[1], x[0]))
    chosen, stems = [], []
    for p, s in ranked:
        st = " ".join(_stem(w) for w in p.split())
        if exclude_title and (" %s " % p) in title:
            continue
        if any(st == o or (" %s " % st) in (" %s " % o) for o in stems):
            continue
        chosen.append((p, round(s, 3)))
        stems.append(st)
        if len(chosen) == n:
            break
    return chosen
