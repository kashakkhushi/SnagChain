"""Forward-looking labels with explicit right-censoring, avoiding optimistic negatives."""
from __future__ import annotations
from collections.abc import Callable
import pandas as pd
SeverityRule=Callable[[pd.Series],bool]
def default_severity_rule(row: pd.Series) -> bool:
    """Use explicit effect codes first; only then conservative severe prose markers."""
    value=str(row.get("severity","")).upper()
    return any(x in value for x in ("EMERGENCY","ABORT","SHUTDOWN","INFLIGHT","HAZARD")) or (not value.strip() and any(x in str(row.text).upper() for x in ("ENGINE FAILURE","SMOKE IN COCKPIT","FIRE","LOSS OF CONTROL")))
def build_labels(events: pd.DataFrame,horizon_days: int=90,severity_rule: SeverityRule=default_severity_rule) -> tuple[pd.DataFrame,pd.DataFrame]:
    """Label only fully observed index events; outcome is strictly after t and <= t+N."""
    e=events.sort_values("ds").copy(); e["is_severe"]=e.apply(severity_rule,axis=1); end=e.ds.max(); labels=pd.Series(pd.NA,index=e.index,dtype="Int64")
    # Search the sorted severe dates per aircraft/system, rather than scanning the full
    # frame for every report. This preserves the exact (t, t+N] contract at FAA scale.
    for _, group in e.groupby(["aircraft_id","ata_system"],sort=False):
        severe_dates=group.loc[group.is_severe,"ds"].sort_values().to_numpy(dtype='datetime64[ns]')
        dates=group.ds.to_numpy(dtype='datetime64[ns]')
        starts=severe_dates.searchsorted(dates,side='right')
        ends=severe_dates.searchsorted(dates+pd.Timedelta(days=horizon_days).to_timedelta64(),side='right')
        values=(ends>starts).astype(int)
        observed=group.ds+pd.Timedelta(days=horizon_days)<=end
        labels.loc[group.index[observed]]=values[observed.to_numpy()]
    e["label"]=labels; kept=e[e.label.notna()].copy(); kept["label"]=kept.label.astype(int)
    overall=pd.DataFrame({"n_events":[len(kept)],"n_positive":[int(kept.label.sum())],"positive_rate":[float(kept.label.mean()) if len(kept) else 0.0],"n_censored_and_excluded":[int(e.label.isna().sum())]})
    yearly=kept.assign(year=kept.ds.dt.year).groupby("year").label.agg(n_events="size",n_positive="sum",positive_rate="mean").reset_index(); return kept,pd.concat([overall,yearly],ignore_index=True,sort=False)
