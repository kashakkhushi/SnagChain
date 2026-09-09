"""Prepare canonical SDRS events and censor-aware labels from user-downloaded FAA CSVs."""
from __future__ import annotations
import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0,'src')
from snag.data.loader import load_sdrs_csv
from snag.data.labeling import build_labels
raw=Path('data/raw'); files=sorted(raw.glob('*.csv'))
if not files: raise SystemExit('No FAA SDRS CSV found in data/raw. Follow data/README.md; this project never fabricates data.')
events=pd.concat([load_sdrs_csv(f)[0] for f in files],ignore_index=True).drop_duplicates('event_id'); labeled,summary=build_labels(events); Path('data/processed').mkdir(parents=True,exist_ok=True); labeled.to_pickle('data/processed/events.pkl'); summary.to_csv('reports/label_summary.csv',index=False); print(summary.to_string(index=False))
