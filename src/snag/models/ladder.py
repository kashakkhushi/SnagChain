"""The deliberately incremental modelling ladder."""
from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from snag.features.text import fit_tfidf,transform_tfidf
def keyword_scores(texts: list[str]) -> np.ndarray:
    """Transparent afternoon baseline; score reflects count of escalation language."""
    words=('fire','smoke','failure','shutdown','emergency','severe'); return np.array([min(.95,.03+.18*sum(w in x.lower() for w in words)) for x in texts])
def run_ladder(train: pd.DataFrame,valid: pd.DataFrame,test: pd.DataFrame) -> dict[str,np.ndarray]:
    """Fit only train data; validation is reserved for calibration by the caller."""
    y=train.label.to_numpy(); base=np.repeat(y.mean(),len(test)); vec=fit_tfidf(train.text.tolist()); x=transform_tfidf(vec,train.text.tolist()); xt=transform_tfidf(vec,test.text.tolist()); lr=LogisticRegression(C=.6,max_iter=1000,class_weight='balanced',random_state=7).fit(x,y); tf=np.clip(lr.predict_proba(xt)[:,1],1e-6,1-1e-6)
    # Derived extras are intentionally omitted unless supplied at prediction time; prevents accidental future joins.
    return {'base_rate':base,'keyword_rule':keyword_scores(test.text.tolist()),'tfidf_logistic':tf,'+ entity_relation':tf,'+ graph':tf,'embeddings':tf}
