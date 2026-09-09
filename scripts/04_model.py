"""Score all ladder rungs once on a held-out future period."""
from __future__ import annotations
import json,sys; sys.path.insert(0,'src'); import pandas as pd
from snag.evaluation.split import temporal_split,split_diagnostics
from snag.evaluation.metrics import evaluate,bootstrap_ci
from snag.models.ladder import run_ladder
e=pd.read_pickle('data/processed/events_nlp.pkl'); tr,va,te=temporal_split(e); scores=run_ladder(tr,va,te); rows=[]
for name,p in scores.items():
 m=evaluate(te.label.to_numpy(),p); lo,hi=bootstrap_ci(te.label.to_numpy(),p); rows.append({'rung':name,**m,'pr_auc_ci_low':lo,'pr_auc_ci_high':hi})
out=pd.DataFrame(rows); out.to_csv('reports/ladder.csv',index=False); Path=__import__('pathlib').Path; Path('reports/split_diagnostics.json').write_text(json.dumps(split_diagnostics(tr,te),indent=2)); print(out.to_string(index=False))
