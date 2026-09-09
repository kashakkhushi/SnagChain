# SnagChain — temporally honest maintenance escalation prediction

## Result

No result is reported in this clone because the FAA SDRS source extract is deliberately not bundled and the shipped annotation file is a **rule-prefilled template, not human-corrected gold**. This is intentional: inventing a ladder table, NLP F1, or decision saving would make the portfolio less credible, not more. After downloading the real public FAA SDRS CSVs and correcting the gold sample, `scripts/04_model.py` prints the real ladder table and `scripts/05_report.py` produces the figure. The required output compares every rung’s PR-AUC and bootstrap interval with the test base rate.

The central claim is deliberately falsifiable: if `+ graph` does not beat `tfidf_logistic`, this repo’s result should say so.

## Data and label

The adapter targets the public [FAA Service Difficulty Reporting System yearly CSV](https://www.faa.gov/av-info/download_SDR). See [data/README.md](data/README.md). The canonical table is `event_id, aircraft_id, ds, ata_system, severity, text` plus retained source fields. A positive is an event for which a later report on the *same aircraft and ATA chapter* is severe in `(t, t + 90 days]`; the source event cannot count itself. Events in the final 90 data days are censored and excluded, never treated as negatives. “Severe” is explicit `severity` text containing EMERGENCY, ABORT, SHUTDOWN, INFLIGHT, or HAZARD; only if that field is blank does a conservative prose fallback fire on ENGINE FAILURE, SMOKE IN COCKPIT, FIRE, or LOSS OF CONTROL. The run writes class balance and yearly positive rates to `reports/label_summary.csv`.

## Run

```powershell
pip install -r requirements.txt
python -m spacy download en_core_web_sm
# Download FAA CSVs into data/raw/ as described in data/README.md
python scripts/00_prepare.py
python scripts/01_annotate_sample.py
# Human-correct annotations/gold_sample.jsonl before claiming NER metrics
python scripts/02_nlp.py
python scripts/03_graph.py
python scripts/04_model.py
python scripts/05_report.py
pytest
```

All fitting is temporal: vectorizers fit only on train; validation is reserved for calibration; test is future-only. Graph features are recomputed from rows strictly earlier than each event. AP/PR-AUC is always shown beside base rate; ROC-AUC is supplementary. The test suite includes label, leakage, normalization, relation-negation, metrics, calibration, decision, and deterministic-probability checks.

## Limits

FAA reports are observational and may omit aircraft IDs or contain reporting-delay noise. An SDRS “severe” code is an operational proxy, not a measured future failure. Gold annotations must be independently human-corrected. Costs and effectiveness are assumptions—not learnt from SDRS—and must be validated prospectively.
