"""Validation-only isotonic calibration."""
from __future__ import annotations
import numpy as np
from sklearn.isotonic import IsotonicRegression
def calibrate_isotonic(validation_y: np.ndarray,validation_p: np.ndarray,test_p: np.ndarray) -> np.ndarray:
    """Fit on validation only. Isotonic is monotone, but ties can move ROC-AUC slightly."""
    return IsotonicRegression(out_of_bounds='clip').fit(validation_p,validation_y).predict(test_p)
