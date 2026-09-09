"""Canonical event-table validation, deliberately strict at the ingestion boundary."""
from __future__ import annotations
import pandas as pd
REQUIRED = ("event_id", "aircraft_id", "ds", "ata_system", "severity", "text")
def validate_events(events: pd.DataFrame) -> pd.DataFrame:
    """Validate canonical events; fail early with an actionable ingestion message."""
    missing = set(REQUIRED) - set(events.columns)
    if missing: raise ValueError(f"Canonical table is missing {sorted(missing)}; adapter must supply all required columns.")
    out = events.copy(); out["ds"] = pd.to_datetime(out["ds"], errors="coerce")
    if out["ds"].isna().any(): raise ValueError("Column ds contains unparsable dates; parse source report dates before validation.")
    if out.event_id.isna().any() or out.event_id.duplicated().any(): raise ValueError("event_id must be populated and unique; retain the source report identifier.")
    for col in ("aircraft_id","ata_system","text"):
        if out[col].isna().any() or out[col].astype(str).str.strip().eq("").any(): raise ValueError(f"{col} is blank; drop or repair rows before canonical validation.")
    return out
