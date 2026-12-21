"""Thermodynamic cycle analyzer: Otto, Diesel and Brayton cycles."""

from .gas import IdealGas, AIR
from .cycles import (otto, diesel, brayton, otto_efficiency, diesel_efficiency,
                     brayton_efficiency, CycleResult, State)
from .plotting import plot_cycle, plot_efficiency_comparison

__all__ = ["IdealGas", "AIR", "otto", "diesel", "brayton", "otto_efficiency",
           "diesel_efficiency", "brayton_efficiency", "CycleResult", "State",
           "plot_cycle", "plot_efficiency_comparison"]
__version__ = "1.0.0"
