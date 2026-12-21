"""Ideal-gas properties of air (cold-air-standard assumptions).

Units used throughout the package:
    pressure P      -> kPa
    temperature T   -> K
    specific volume -> m^3/kg
    energy          -> kJ/kg
    entropy s       -> kJ/(kg*K)
"""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class IdealGas:
    name: str = "Air"
    cp: float = 1.005   # kJ/(kg*K)
    cv: float = 0.718   # kJ/(kg*K)

    @property
    def R(self) -> float:
        """Specific gas constant, kJ/(kg*K)."""
        return self.cp - self.cv

    @property
    def k(self) -> float:
        """Ratio of specific heats cp/cv."""
        return self.cp / self.cv

    def volume(self, P: float, T: float) -> float:
        """Specific volume from the ideal gas law Pv = RT."""
        return self.R * T / P

    def entropy(self, P: float, T: float, P_ref: float, T_ref: float) -> float:
        """Entropy relative to a reference state (s_ref = 0)."""
        return self.cp * math.log(T / T_ref) - self.R * math.log(P / P_ref)


AIR = IdealGas()
