"""Chronological split and overlap diagnostics."""
from __future__ import annotations
import pandas as pd
def temporal_split(events: pd.DataFrame, train_fraction: float=.6, validation_fraction: float=.2) -> tuple[pd.DataFrame,pd.DataFrame,pd.DataFrame]:
    """Split by unique dates so no event date is shared across partitions."""
    dates=sorted(events.ds.unique()); a=dates[max(0,int(len(dates)*train_fraction)-1)]; b=dates[max(0,int(len(dates)*(train_fraction+validation_fraction))-1)]; train=events[events.ds<=a]; valid=events[(events.ds>a)&(events.ds<=b)]; test=events[events.ds>b]
    if not len(train) or not len(valid) or not len(test): raise ValueError('Need at least three chronological date bands for train/validation/test.')
    return train.copy(),valid.copy(),test.copy()
def split_diagnostics(train: pd.DataFrame,test: pd.DataFrame,horizon_days: int=90) -> dict[str,object]:
    """Expose—not hide—aircraft/system observations straddling an outcome window."""
    return {'train_max_date':str(train.ds.max().date()),'test_min_date':str(test.ds.min().date()),'event_id_overlap':int(len(set(train.event_id)&set(test.event_id))),'aircraft_overlap_within_horizon':int(sum(((test.aircraft_id==r.aircraft_id)&(test.ata_system==r.ata_system)&((test.ds-r.ds).dt.days<=horizon_days)).any() for r in train.itertuples()))}
