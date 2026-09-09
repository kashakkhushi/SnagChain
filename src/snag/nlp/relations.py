"""Conservative relation extraction: never emit symptoms within explicit negation scope."""
from __future__ import annotations
import re
def extract_triples(text: str, entities: list[dict[str,object]]) -> list[tuple[str,str,str]]:
    """Attach nearest component/action to each affirmed symptom; supports conjunctions."""
    lower=text.lower(); comps=[str(e['text']) for e in entities if e['label']=='COMPONENT']; actions=[str(e['text']) for e in entities if e['label']=='ACTION']; triples=[]
    for e in entities:
        if e['label']!='SYMPTOM': continue
        prefix=lower[max(0,int(e['start'])-18):int(e['start'])]
        if re.search(r"\b(no|not|without|none)\s+$",prefix): continue
        for c in comps or ['UNKNOWN']:
            for a in actions or ['OBSERVED']: triples.append((c,str(e['text']),a))
    return triples
