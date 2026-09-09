"""Non-text features available at report time."""
from __future__ import annotations
import pandas as pd
def tabular_features(events: pd.DataFrame) -> pd.DataFrame:
    """Use first-observed date only as a modest age proxy, never future events."""
    e=events.copy(); first=e.groupby('aircraft_id').ds.transform('min'); return pd.DataFrame({'aircraft_age_proxy_days':(e.ds-first).dt.days,'ata_system':e.ata_system,'report_length':e.text.str.len(),'prior_event_count':[int(((e.aircraft_id==r.aircraft_id)&(e.ds<r.ds)).sum()) for r in e.itertuples()]})
