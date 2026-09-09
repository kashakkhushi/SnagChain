"""Imbalance-aware, bootstrapped evaluation."""
from __future__ import annotations
import numpy as np
from sklearn.metrics import average_precision_score,roc_auc_score,brier_score_loss
def ece(y: np.ndarray,p: np.ndarray,bins: int=10) -> float:
    """Expected calibration error with equal-width bins."""
    return float(sum(abs(y[(p>=i/bins)&(p<=(i+1)/bins)].mean()-p[(p>=i/bins)&(p<=(i+1)/bins)].mean())*np.mean((p>=i/bins)&(p<=(i+1)/bins)) for i in range(bins) if np.any((p>=i/bins)&(p<=(i+1)/bins))))
def precision_recall_at_k(y: np.ndarray,p: np.ndarray, fractions: tuple[float,...]=(0.01,.05,.1)) -> dict[str,float]:
    """Capacity metrics; k rounds up so a tiny test set still has a programme."""
    order=np.argsort(-p); out={}
    for f in fractions:
        k=max(1,int(np.ceil(len(y)*f))); chosen=y[order[:k]]; out[f'precision@{int(f*100)}%']=float(chosen.mean()); out[f'recall@{int(f*100)}%']=float(chosen.sum()/max(1,y.sum()))
    return out
def evaluate(y: np.ndarray,p: np.ndarray) -> dict[str,float]:
    """Always pair AP with its base-rate floor; ROC is supplemental only."""
    out={'base_rate':float(y.mean()),'pr_auc':float(average_precision_score(y,p)),'brier':float(brier_score_loss(y,p)),'ece':ece(y,p)}; out['roc_auc']=float(roc_auc_score(y,p)) if len(np.unique(y))>1 else float('nan'); return out|precision_recall_at_k(y,p)
def bootstrap_ci(y: np.ndarray,p: np.ndarray,n: int=300,seed: int=7) -> tuple[float,float]:
    """Percentile AP interval, retaining class-degenerate draws only when meaningful."""
    rng=np.random.default_rng(seed); vals=[]
    for _ in range(n):
        ix=rng.integers(0,len(y),len(y));
        if len(np.unique(y[ix]))>1: vals.append(average_precision_score(y[ix],p[ix]))
    return tuple(np.quantile(vals,[.025,.975])) if vals else (float('nan'),float('nan'))
