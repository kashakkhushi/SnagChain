"""Decision analysis separates measured predictions from operational assumptions."""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
@dataclass(frozen=True)
class InspectionCosts:
    """Assumptions, centralized so operations can replace them before a trial."""
    cost_missed_failure: float=100_000.; cost_inspection: float=1_000.; effectiveness: float=.5
def choose_inspections(scores: np.ndarray,costs: InspectionCosts,capacity: float=.05) -> np.ndarray:
    """Inspect highest expected avoidable-loss cases, subject to capacity."""
    n=max(0,int(np.floor(len(scores)*capacity))); chosen=np.zeros(len(scores),dtype=bool); chosen[np.argsort(-scores)[:n]]=scores[np.argsort(-scores)[:n]]*costs.effectiveness*costs.cost_missed_failure>costs.cost_inspection; return chosen
def expected_cost(y: np.ndarray,flagged: np.ndarray,costs: InspectionCosts) -> float:
    """Inspection reduces only the assumed fraction of failures it catches."""
    return float((~flagged*y*costs.cost_missed_failure).sum()+(flagged*y*costs.cost_missed_failure*(1-costs.effectiveness)).sum()+flagged.sum()*costs.cost_inspection)
def required_effectiveness(scores: np.ndarray,costs: InspectionCosts,capacity: float=.05) -> float:
    """Break-even effectiveness at the marginal selected score; >1 means cannot pay."""
    n=max(1,int(len(scores)*capacity)); return float(costs.cost_inspection/(max(scores[np.argsort(-scores)[:n]])*costs.cost_missed_failure))
