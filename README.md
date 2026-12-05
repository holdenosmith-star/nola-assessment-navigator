# NOLA Assessment Navigator

A student prototype that helps New Orleans property owners understand their property assessment, the exemptions they can claim, and how to appeal. It is **not** an official tool of the Orleans Parish Assessor, the City of New Orleans or the Louisiana Tax Commission. It gives general information, not legal or tax advice.

**Live site:** https://holdenosmith-star.github.io/nola-assessment-navigator/

## What's on the site

- **Ask a question:** plain-language answers built from 37 facts checked against official sources, each answer showing its sources.
- **Look up a property:** type-ahead address search over the Louisiana Tax Commission's tax-year-2026 Orleans roll (163,135 records). Shows market, assessed, exemption and taxable values, an estimated 2026 citywide + levee tax, red/yellow/green cost ratings against the district, and a Zillow link.
- **Compare districts (Layer 3, market context):** for each of the 7 assessment districts, the median Assessor value, the median recent sale price (2023–2025) and its change, Assessor value as a share of sale price, homestead share, the median tax for a homestead home, and Zillow for-sale and for-rent counts (Dec. 4, 2026). A looked-up property also gets a short market note for its district.
- **Find homes for sale or rent:** live Zillow listings grouped by assessment district.

## What works on GitHub Pages and what doesn't

| Feature | On GitHub Pages | Inside claude.ai |
| --- | --- | --- |
| Property lookup, ratings, Zillow link | Works | Works |
| Compare districts (market context) | Works | Works |
| Questions | Basic mode: shows the matching sourced facts | AI-written answers from the same facts |
| Zillow listings by district | Not available (shows a message) | Works with the viewer's Zillow connector |

The AI answers and live listings use claude.ai features that only exist when the page is opened there. The claude.ai version: https://claude.ai/artifact/UQGQYtKuBxbWEM2beVZVSE

## Files

| Path | What it is |
| --- | --- |
| `index.html` | The whole site (HTML, CSS and JavaScript in one file) |
| `p/*.json` | Property records from the tax roll, split into 27 files by the street's first letter (owner names and mailing addresses removed) |
| `docs/report.html` | Data milestone report: charts, data dictionary, address-matching tests, test questions |
| `docs/charts/` | The four exploratory charts |
| `data/data_dictionary.csv` | Meaning of all 115 roll fields |
| `data/nola_millage_2026.csv` | 2026 New Orleans tax rates scraped from the City Treasury |
| `data/district_ctx.json` | District market statistics behind the Compare districts table |
| `data/zillow_zip_counts_2026-12-04.csv` | Zillow for-sale and for-rent counts by ZIP code |
| `tests/` | 25-question owner test set, test runner and results before and after fixes |
| `data/matcher.py`, `data/eda.py` | Address matcher and EDA code |
| `CLAUDE.md` | Project instructions, domain knowledge, sources and design decisions |

## Data sources

- Louisiana Tax Commission, certified Orleans Parish roll, tax year 2026 (stax.latax.la.gov)
- City of New Orleans Bureau of the Treasury, 2026 millage rates
- Orleans Parish Assessor forms; New Orleans City Council appeals page; Louisiana Constitution Art. VII; Louisiana Legislative Auditor
- Zillow: listing counts by ZIP code (Dec. 4, 2026) on both versions; live listings in the claude.ai version only

Full citations are in `CLAUDE.md` §6.

## Run the tests

```
python3 -c "import re;h=open('index.html').read();open('/tmp/t.js','w').write(re.search(r'<script>(.*)</script>',h,re.S).group(1))"
node tests/run.js /tmp/t.js tests/results.json
```

Run it from the repo folder.
