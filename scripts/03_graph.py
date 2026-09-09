"""Build auditable date-stamped graphs and strictly as-of event features."""
from __future__ import annotations
import sys; sys.path.insert(0,'src'); import pandas as pd
from snag.graph.build import build_graphs
from snag.graph.features import asof_graph_features
e=pd.read_pickle('data/processed/events_nlp.pkl'); co,su=build_graphs(e); f=asof_graph_features(e); f.to_csv('data/processed/graph_features.csv',index=False); print({'co_nodes':co.number_of_nodes(),'co_edges':co.number_of_edges(),'succession_edges':su.number_of_edges()})
