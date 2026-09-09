"""Date-stamped graphs; construction does not itself make them usable as-of."""
from __future__ import annotations
import networkx as nx
import pandas as pd
def build_graphs(events: pd.DataFrame,horizon_days: int=90) -> tuple[nx.Graph,nx.DiGraph]:
    """Create co-occurrence and symptom succession graphs with edge creation dates."""
    co=nx.Graph(); succ=nx.DiGraph()
    for row in events.sort_values('ds').itertuples():
        symptoms=list(getattr(row,'symptoms',[]) or []); components=list(getattr(row,'components',[]) or [])
        nodes=components+symptoms
        for a in nodes: co.add_node(a,created_at=row.ds)
        for i,a in enumerate(nodes):
            for b in nodes[i+1:]: co.add_edge(a,b,created_at=row.ds)
        future=events[(events.aircraft_id==row.aircraft_id)&(events.ata_system==row.ata_system)&(events.ds>row.ds)&(events.ds<=row.ds+pd.Timedelta(days=horizon_days))]
        for a in symptoms:
            for later in future.itertuples():
                for b in list(getattr(later,'symptoms',[]) or []): succ.add_edge(a,b,created_at=later.ds)
    return co,succ
