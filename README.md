# keyword-suggester

**Get a ranked list of candidate keywords for your submission straight from the manuscript,
with near-duplicates removed and (optionally) phrases already in the title excluded.**

Part of the *Research Automation Toolkit*: 100 open tools for daily research work.

## Why

Keywords drive indexing and discoverability, and many journals ask for keywords that are *not*
in the title. Authors often pick them in the last minute of a submission form. Extracting the
phrases that actually characterize the text is a solved information-retrieval problem; this tool
applies it locally.

## How it works

1. Text is cleaned (LaTeX commands, citations, math, URLs) and split into candidate phrases at
   stopwords and punctuation (RAKE: Rose et al., 2010).
2. Each phrase is scored by word degree / frequency, weighted by phrase frequency.
3. Optionally, words are re-weighted by TF-IDF against a background corpus of papers in your field,
   so generic field words ("model", "network") sink and distinctive ones rise.
4. Stem-level duplicates and sub-phrases of better phrases are removed.

## Usage

```bash
pip install .
keyword-suggester manuscript.tex -n 6 --exclude-title
keyword-suggester paper.md --background "related_papers/*.txt" --json
```

## Testing

```bash
python -m unittest discover -s tests -t .
```

## License

MIT (c) JANIN A APURBA
