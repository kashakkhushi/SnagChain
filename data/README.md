# Data

Reported analysis uses FAA SDRS yearly CSV exports, not bundled here. Download 2022–2024 from [FAA SDR download](https://www.faa.gov/av-info/download_SDR), place them in `data/raw/`, then run `python scripts/00_prepare.py`. Raw files are ignored because they are large, mutable public extracts. `load_sdrs_csv` documents expected fields and fails loudly for changed layouts.

`annotations/gold_sample.jsonl` is a seed-fixed annotation template, **not human-corrected gold**. Do not call its rule prefill a real NLP evaluation. For a real result, two maintainers should correct spans independently (COMPONENT, SYMPTOM, ACTION), adjudicate disagreements, and set `human_corrected: true`.
