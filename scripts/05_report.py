"""Render a small reliability figure and write evidence only when an actual run exists."""
from __future__ import annotations
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
p=Path('reports/ladder.csv')
if not p.exists(): raise SystemExit('Run scripts/04_model.py first.')
d=pd.read_csv(p); fig,ax=plt.subplots(); ax.bar(d.rung,d.pr_auc); ax.tick_params(axis='x',rotation=35); ax.set_ylabel('Test PR-AUC'); fig.tight_layout(); Path('reports/figures').mkdir(parents=True,exist_ok=True); fig.savefig('reports/figures/ladder.png',dpi=160); print('Wrote reports/figures/ladder.png')
