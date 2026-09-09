"""Write a random, rule-prefilled template; humans must correct every span."""
from __future__ import annotations
import json,sys
sys.path.insert(0,'src'); import pandas as pd
from snag.nlp.ner import rule_entities
e=pd.read_pickle('data/processed/events.pkl').sample(n=min(200,len(pd.read_pickle('data/processed/events.pkl'))),random_state=7); vocab={'COMPONENT':['pump','valve','generator','engine'],'SYMPTOM':['leak','crack','failure','vibration'],'ACTION':['replaced','inspected','repaired']}
with open('annotations/gold_sample.jsonl','w',encoding='utf8') as f:
 for r in e.itertuples(): f.write(json.dumps({'id':r.event_id,'text':r.text,'entities':rule_entities(r.text,vocab),'prefilled_by_rules':True,'human_corrected':False})+'\n')
print('Wrote rule-prefilled template: human correction is required before evaluation.')
