# SnagChain

**A temporally honest NLP and graph pipeline for forecasting escalation from FAA aircraft-maintenance defect narratives.**

> **Status: data-ready, not results-ready.** The public FAA Service Difficulty Reporting System (SDRS) extract is intentionally not committed and `annotations/gold_sample.jsonl` is rule-prefilled, not human-corrected gold. This repository therefore publishes no PR-AUC, NER F1, calibration, or inspection-saving claim. Inventing those results would defeat the purpose of the project.

The falsifiable question is simple: **does NLP plus graph history beat a boring text baseline on genuinely future data?** If it does not, the final report should say so.

## Problem and label

Given a free-text maintenance defect report, rank reports most likely to be followed by a severe report on the **same aircraft** and **same ATA system** within `N` days (default 90).

```text
index report at t ───── observable outcome window: (t, t + 90 days] ─────►
                              later severe report? => positive
```

- The source report never counts as its own outcome.
- The lower bound is strict and the horizon upper bound is inclusive.
- Events in the final `N` days of the extract are right-censored and excluded—not labelled negative.
- The current severe proxy first uses source `severity` values containing `EMERGENCY`, `ABORT`, `SHUTDOWN`, `INFLIGHT`, or `HAZARD`. Only when that field is blank does it use conservative text fallbacks: `ENGINE FAILURE`, `SMOKE IN COCKPIT`, `FIRE`, or `LOSS OF CONTROL`.

That definition is intentionally visible and contestable; it is not a claim that SDRS records a ground-truth failure outcome.

## Model ladder

| Rung | Method | Purpose |
|---|---|---|
| 1 | Training base rate | Required prevalence floor |
| 2 | Severity-keyword score | Honest engineer-in-an-afternoon baseline |
| 3 | Word + character TF–IDF logistic regression | Lexical signal from maintenance prose |
| 4 | TF–IDF + entities/relations | Value of structured NLP |
| 5 | Rung 4 + as-of graph features | Value of component/symptom history |
| 6 | Sentence embeddings + gradient boosting | Dense semantic signal |

Every rung must be scored once on the held-out future test period using PR-AUC (average precision), shown beside the test base rate and a bootstrap confidence interval. ROC-AUC is supplementary only. If rung 5 does not beat rung 3, that negative result belongs in the README.

## Data

The intended source is the FAA’s public [Service Difficulty Reports yearly download](https://www.faa.gov/av-info/download_SDR). Download one or more yearly CSVs, place them under `data/raw/`, and run the preparation script. Raw data is ignored because it is large, mutable, and should be handled under your organisation’s data policy.

The canonical adapter output is:

```text
event_id | aircraft_id | ds | ata_system | severity | text | source fields...
```

See [data/README.md](C:\Users\Kashak\Desktop\SnagChain\data\README.md) for the ingestion and annotation instructions. The adapter fails loudly when it cannot map an FAA export layout; it does not guess silently.

## Temporal integrity

This project treats leakage as a correctness bug.

- No random split: train is earlier than validation, which is earlier than the one-time test period.
- TF–IDF vocabularies fit on training text only.
- Graph features are computed using records strictly before each event date.
- Censored tail events are excluded.
- Each evaluation shows the base rate alongside PR-AUC.
- A shuffled-label check must collapse every rung to the base rate before results are interpreted.

## Run

Use Python 3.11 or 3.12 in a clean environment:

```powershell
python -m pip install -r requirements.txt
python -m spacy download en_core_web_sm

# Download FAA SDRS files into data/raw/ first.
python scripts/00_prepare.py
python scripts/01_annotate_sample.py

# Manually correct annotations/gold_sample.jsonl before reporting NLP metrics.
python scripts/02_nlp.py
python scripts/03_graph.py
python scripts/04_model.py
python scripts/05_report.py
python -m pytest -q
```

After a real run, the generated outputs are:

```text
reports/label_summary.csv      class balance and yearly base-rate drift
reports/ladder.csv             temporal-test ladder and AP intervals
reports/split_diagnostics.json split/overlap diagnostics
reports/figures/ladder.png     rendered ladder comparison
```

## Annotation protocol

The entity types are `COMPONENT`, `SYMPTOM`, and `ACTION`. `scripts/01_annotate_sample.py` creates a seed-fixed sample of up to 200 reports and clearly marks its spans as **rule-prefilled**. Those spans must be corrected by humans (ideally independently, then adjudicated) before they can be used as gold evaluation data. Never evaluate a learned model against the same rules used to generate its training labels.

Relation extraction must respect negation: “no leak found” must not create a leak relation; “leak found; no fault in pump” must retain the leak and negate only the pump fault.

## Decision layer

The policy ranks reports under a capacity constraint. Missed-failure cost, inspection cost, and inspection effectiveness are explicit **assumptions**, not values learned from SDRS. The key operational output is break-even effectiveness—the effectiveness a real inspection programme must beat before a pilot can pay for itself. See [reports/DECISION_MEMO.md](C:\Users\Kashak\Desktop\SnagChain\reports\DECISION_MEMO.md).

## Known gaps — required before calling this complete

- [ ] Download, freeze, and document the exact FAA SDRS extracts used.
- [ ] Run the complete pipeline on real data and paste the actual ladder output.
- [ ] Create a human-corrected, adjudicated gold sample and report genuine entity/relation metrics.
- [ ] Finish trained spaCy NER, dependency relation extraction, embedding model, and graph augmentation.
- [ ] Expand test coverage to 40+ tests, including end-to-end shuffled-label and as-of graph leakage checks.
- [ ] Render all figures and replace this status block with reproducible findings.

## Limits

SDRS is observational, not a complete maintenance log. It can have missing or inconsistent aircraft IDs, duplicated reports, reporting delays, and a severe-event proxy that is not a measured failure outcome. A prediction score also does not establish that inspection prevents escalation; that needs a prospective, controlled operational trial.
