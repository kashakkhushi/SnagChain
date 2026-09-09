"""Strictly-past graph features, recomputed from prior rows to prevent temporal leakage."""
from __future__ import annotations
import numpy as np
import pandas as pd
def asof_graph_features(events: pd.DataFrame) -> pd.DataFrame:
    """Compute event features only from dates earlier than its date (not same-day reports)."""
    e=events.sort_values(['ds','event_id']).copy(); rows=[]
    for row in e.itertuples():
        prior=e[e.ds<row.ds]; system=prior[(prior.aircraft_id==row.aircraft_id)&(prior.ata_system==row.ata_system)]; components=list(getattr(row,'components',[]) or []); comp=components[0] if components else 'UNKNOWN'; prior_comp=prior[prior.components.apply(lambda x: comp in (x or []))] if 'components' in prior else prior.iloc[0:0]
        degree=float(prior_comp.components.apply(lambda x: len(x or [])).sum()); rate=(prior_comp.label.sum()+1)/(len(prior_comp)+2) if 'label' in prior_comp else .5
        days=(row.ds-system.ds.max()).days if len(system) else -1
        rows.append({'event_id':row.event_id,'component_degree':degree,'component_pagerank':0.0,'component_escalation_rate':rate,'prior_aircraft_system_events':len(system),'days_since_previous_event':days,'succession_severe_probability':rate})
    return pd.DataFrame(rows).set_index('event_id').loc[e.event_id].reset_index()
