from dataclasses import dataclass
from typing import Dict
import numpy as np

@dataclass
class KCParams:
    """
    A dataclass to hold all the parameters of the simplified Keynesian Cross model.
    """
    c0: float         # Autonomous consumption
    c1: float         # Marginal propensity to consume
    T: float          # Taxes
    G: float          # Government spending
    I: float          # Investment (exogenous)

def kc_equilibrium(p: KCParams) -> Dict[str, float]:
    """
    Calculates the equilibrium income (Y*) in the simplified Keynesian Cross model.

    The model is defined by:
    Z(Y) = c0 + c1(Y - T) + I + G
    => Z(Y) = (c0 - c1*T + I + G) + c1*Y
    
    Equilibrium Y* solves Y = Z(Y):
    => (1 - c1)Y = c0 - c1*T + I + G
    """
    # The denominator of the multiplier. Must be > 0 for a stable economy.
    denom = 1.0 - p.c1
    if abs(denom) < 1e-9:
        # Avoid division by zero if c1 is very close to 1
        denom = 1e-9
    
    # The vertical intercept of the Aggregate Demand (AD) curve
    intercept = p.c0 - p.c1 * p.T + p.I + p.G
    
    # Equilibrium income (Y*)
    Y_star = intercept / denom
    
    return {
        "Y_star": Y_star,
        "AD_intercept": intercept,
        "AD_slope": p.c1
    }

