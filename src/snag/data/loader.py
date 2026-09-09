"""Adapters for public SDRS and ASRS exports; neither invents missing identifiers."""
from __future__ import annotations
import re
from pathlib import Path
import pandas as pd
from .schema import validate_events
def _find(columns: list[str], choices: tuple[str,...]) -> str | None:
    normalized={re.sub(r"[^a-z0-9]","",c.lower()):c for c in columns}
    return next((normalized[x] for x in choices if x in normalized),None)
def normalize_ata(x: object) -> str:
    """Keep ATA chapter only: source systems mix 27, 27-00 and ATA 27."""
    m=re.search(r"\d{2}",str(x)); return m.group(0) if m else "00"
def load_sdrs_csv(path: str | Path) -> tuple[pd.DataFrame,pd.DataFrame]:
    """Adapt FAA yearly CSV to canonical columns and audit discarded records."""
    raw=pd.read_csv(path, dtype=str, low_memory=False); cols=list(raw.columns)
    mapping={"event_id":_find(cols,("operatorcontrolnumber","reportnumber","sdrnumber","recordid","id")),"aircraft_id":_find(cols,("registrynnumber","nnumber","registrationnumber","tailnumber")),"ds":_find(cols,("difficultydate","reportdate","date","eventdate")),"ata_system":_find(cols,("jasccode","ata","atachapter","jasc")),"severity":_find(cols,("natureofconditiona","effectonflight","severity","occurrencecode","failurecode")),"text":_find(cols,("discrepancy","narrative","description","remarks","defectdescription"))}
    absent=[k for k,v in mapping.items() if v is None]
    if absent: raise ValueError(f"Unrecognised SDRS layout; missing source mapping for {absent}. See data/README.md and update adapter.")
    out=pd.DataFrame({k:raw[v] for k,v in mapping.items()}); out["event_id"]="sdrs-"+out.event_id.fillna('').astype(str); out["aircraft_id"]=out.aircraft_id.fillna('').astype(str).str.upper().str.replace(r"[^A-Z0-9]","",regex=True); out["ata_system"]=out.ata_system.map(normalize_ata)
    bad=out.aircraft_id.eq("")|out.text.fillna("").str.strip().eq("")|out.ds.isna()|out.event_id.eq('sdrs-'); audit=pd.DataFrame({"reason":["missing aircraft/date/text/id"],"rows":[int(bad.sum())]})
    return validate_events(out.loc[~bad].reset_index(drop=True)),audit
def load_asrs_csv(path: str | Path) -> tuple[pd.DataFrame,pd.DataFrame]:
    """Adapt an ASRS export when it contains maintenance narrative and aircraft identity."""
    return load_sdrs_csv(path)
