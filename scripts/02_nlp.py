"""Normalise text and create rule-derived entity lists without claiming gold performance."""
from __future__ import annotations
import sys; sys.path.insert(0,'src'); import pandas as pd
from snag.nlp.normalize import load_maps,normalize_text,map_coverage
from snag.nlp.ner import rule_entities
e=pd.read_pickle('data/processed/events.pkl'); a,aliases=load_maps('data'); e['normalized_text']=e.text.map(lambda x:normalize_text(x,a,aliases)); vocab={'COMPONENT':['pump','valve','generator','engine'],'SYMPTOM':['leak','crack','failure','vibration'],'ACTION':['replaced','inspected','repaired']}; e['entities']=e.normalized_text.map(lambda x:rule_entities(x,vocab)); e['components']=e.entities.map(lambda x:[z['text'] for z in x if z['label']=='COMPONENT']); e['symptoms']=e.entities.map(lambda x:[z['text'] for z in x if z['label']=='SYMPTOM']); e.to_pickle('data/processed/events_nlp.pkl'); print({'abbreviation_token_coverage':map_coverage(e.text.tolist(),a)})
