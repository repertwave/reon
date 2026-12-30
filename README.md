# REON 1.0 – Repertwave Epoch Observation Network

REON tells from the HTML of a web page whether the website **looks outdated** or **looks modern**,
the way a person would judge it from a screenshot. No browser, no screenshot, no network access:
one HTML file in, one verdict out, in a few milliseconds.

```
$ reon examples/old.html
outdated  (outdated 87%, modern 0%)
  - subpages as .htm files
  - fixed widths in HTML
  - spacing built with &nbsp;

$ reon examples/modern.html
modern  (outdated 0%, modern 97%)
  - modern app build (Vite)
  - built for mobile
  - HTML5
```

Both example pages are invented.

## How well it works

Measured on 140 German business websites that REON had never seen. Each one was judged blind
from a screenshot as *outdated*, *okay* or *modern*.

| Verdict | Threshold | Correct on the blind test | Cross-validation (1,014 judgments) |
|---|---|---|---|
| looks outdated | 0.6 | **34 of 37 (92 %)** | 90 % precision, 36 % recall |
| looks modern | 0.8 | **36 of 39 (92 %)** | 89 % precision, 31 % recall |

Please read these numbers with their limits:

- **REON is built to be right, not to be complete.** It only speaks when it is fairly sure. Most
  pages get *no confident verdict*. It finds roughly a third of the pages that look outdated, and
  a smaller share of the pages that look modern.
- **One rater.** All human judgments come from one person. Taste differs; another rater would
  move the numbers.
- **Small test set.** With 37 and 39 hits, the true precision could plausibly be anywhere between
  about 80 % and 97 %.
- **German small-business websites.** Trained and tested on those. Other countries and other kinds
  of sites (shops of large brands, web apps) may behave differently.
- **The thresholds were fixed by cross-validation before looking at the test set.**

A third verdict, *looks AI-generated*, reached only 72 to 80 % and is **not** included.

## What it is

REON 1.0 is deliberately small: a logistic regression over 347 features of the HTML (tables used
for layout, `<font>` tags, copyright year, viewport, CSS variables, modern image formats, build
tools, fonts …). It learned from two sources:

1. **1,014 human judgments** of screenshots (outdated / okay / modern).
2. **2,487 judgments of an image model**, the *teacher*: OpenCLIP ViT-L/14 embeddings of
   screenshots with a logistic regression on top, trained on the same human judgments.

The teacher sees the page; REON only reads the code. This distillation is what makes REON fast
enough to run on millions of pages. The teacher, the screenshots and the judged websites are not
published.

## Install and use

```bash
pip install git+https://github.com/repertwave/reon
reon page.html                      # a saved HTML file
curl -s https://example.org | reon -  # from stdin
reon --url https://example.org      # fetches exactly one page
reon page.html --json               # machine-readable
```

```python
from reon import assess
assess(html)
# {'verdict': 'outdated', 'probabilities': {'outdated': 0.87, 'modern': 0.0},
#  'reasons': [...], 'model': 'REON 1.0'}
```

Only fetch pages you are allowed to fetch, and respect `robots.txt`. REON fetches nothing on its
own.

## Data and privacy

The model file (`reon/reon-1.0.json`) contains only weights for named technical features such as
`has_table` or `ff_verdana`. It contains no domains, no company or person names, no text from any
website. Feature names with digits (versions, years) and rare features (on fewer than 1 % of the
training pages) were removed before training.

## License

Code and weights: [CC BY-NC 4.0](LICENSE). Free for personal use, research and your own
non-commercial workflow, with attribution "REON by Repertwave". For commercial use, please ask:
repertwave.de.

## About

REON comes from [Repertwave](https://repertwave.de), which analyzes German company websites for web
agencies and freelancers. In Repertwave, the same model marks pages as *Wirkt veraltet* or
*Wirkt modern* and lets you filter by it. Model on Hugging Face:
[repertwave/reon-1.0](https://huggingface.co/repertwave/reon-1.0).

### Kurz auf Deutsch

REON erkennt aus dem HTML einer Webseite, ob sie veraltet oder modern wirkt. Auf 140 neuen,
blind bewerteten Webseiten lag es bei „veraltet“ in 34 von 37 Fällen richtig, bei „modern“ in
36 von 39. Es urteilt nur, wenn es sich sicher ist. Nutzung frei für eigene, nicht-kommerzielle
Zwecke (CC BY-NC 4.0).
