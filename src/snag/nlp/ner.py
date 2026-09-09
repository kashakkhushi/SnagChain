"""Rule-seeded spaCy NER and gold-only evaluation utilities."""
from __future__ import annotations
from collections import Counter
from typing import Any
def rule_entities(text: str, vocabulary: dict[str,list[str]]) -> list[dict[str,Any]]:
    """Case-insensitive seed recogniser with deterministic non-overlapping spans."""
    found=[]; low=text.lower()
    for label,terms in vocabulary.items():
        for term in terms:
            start=low.find(term.lower())
            if start>=0: found.append({"start":start,"end":start+len(term),"label":label,"text":text[start:start+len(term)]})
    return sorted({(x['start'],x['end'],x['label']):x for x in found}.values(),key=lambda x:(x['start'],x['end']))
def entity_scores(gold: list[list[dict[str,Any]]],pred: list[list[dict[str,Any]]]) -> dict[str,dict[str,float]]:
    """Exact-span P/R/F1 against independently corrected gold annotations."""
    labels={x['label'] for group in gold+pred for x in group}; out={}
    for label in labels:
        g={(i,x['start'],x['end']) for i,a in enumerate(gold) for x in a if x['label']==label}; p={(i,x['start'],x['end']) for i,a in enumerate(pred) for x in a if x['label']==label}; tp=len(g&p); precision=tp/len(p) if p else 0.; recall=tp/len(g) if g else 0.; out[label]={"precision":precision,"recall":recall,"f1":2*precision*recall/(precision+recall) if precision+recall else 0.,"n_gold":len(g)}
    return out
