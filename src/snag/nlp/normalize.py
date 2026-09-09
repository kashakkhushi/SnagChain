"""Normalisation keeps mechanical tokens while making lexical variants comparable."""
from __future__ import annotations
import json,re
from pathlib import Path
def load_maps(directory: str | Path) -> tuple[dict[str,str],dict[str,str]]:
    """Read editable maps rather than hiding domain vocabulary in code."""
    p=Path(directory); return json.loads((p/'abbreviations.json').read_text()),json.loads((p/'aliases.json').read_text())
def normalize_text(text: object, abbreviations: dict[str,str], aliases: dict[str,str]) -> str:
    """Expand whole tokens once; idempotence protects repeated processing."""
    s=re.sub(r"\s+"," ",str(text).upper()).strip()
    for source,target in {**abbreviations,**aliases}.items(): s=re.sub(rf"(?<!\w){re.escape(source.upper())}(?!\w)",target.upper(),s,flags=re.I)
    return s
def map_coverage(texts: list[str], mapping: dict[str,str]) -> float:
    tokens=" ".join(texts).upper().split(); return sum(t in mapping for t in tokens)/max(1,len(tokens))
