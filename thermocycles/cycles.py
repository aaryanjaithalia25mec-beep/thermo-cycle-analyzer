"""Air-standard power cycles: Otto, Diesel and Brayton.

Each function returns a CycleResult holding the four thermodynamic states,
the heat and work per kg of air, and the thermal efficiency.
"""

from dataclasses import dataclass, field
from typing import List, Optional
import math

import numpy as np

from .gas import AIR, IdealGas


@dataclass
class State:
    number: int
    P: float  # kPa
    T: float  # K
    v: float  # m^3/kg
    s: float  # kJ/(kg*K), relative to state 1


@dataclass
class CycleResult:
    name: str
    states: List[State]
    q_in: float       # kJ/kg
    q_out: float      # kJ/kg
    w_net: float      # kJ/kg
    efficiency: float
    extra: dict = field(default_factory=dict)
    gas: IdealGas = AIR

    def summary(self) -> str:
        lines = [f"=== {self.name} cycle ({self.gas.name}, cold-air-standard) ==="]
        lines.append(f"{'State':>5} {'P [kPa]':>11} {'T [K]':>10} {'v [m3/kg]':>11} {'s [kJ/kgK]':>11}")
        for st in self.states:
            lines.append(f"{st.number:>5} {st.P:>11.1f} {st.T:>10.1f} {st.v:>11.4f} {st.s:>11.4f}")
        lines.append("")
        lines.append(f"Heat added      q_in  = {self.q_in:8.1f} kJ/kg")
        lines.append(f"Heat rejected   q_out = {self.q_out:8.1f} kJ/kg")
        lines.append(f"Net work        w_net = {self.w_net:8.1f} kJ/kg")
        lines.append(f"Thermal efficiency    = {self.efficiency * 100:8.2f} %")
        for key, val in self.extra.items():
            lines.append(f"{key:<22}= {val:8.3f}")
        return "\n".join(lines)

    def process_paths(self, n: int = 60):
        """Points along each process for plotting.

        Every process here (isentropic, constant-volume, constant-pressure,
        and the irreversible compression/expansion) is drawn as a polytropic
        path, i.e. ln P and ln T vary linearly between the end states.
        """
        paths = []
        states = self.states + [self.states[0]]
        ref = self.states[0]
        for a, b in zip(states[:-1], states[1:]):
            t = np.linspace(0.0, 1.0, n)
            P = np.exp(np.log(a.P) + t * (np.log(b.P) - np.log(a.P)))
            T = np.exp(np.log(a.T) + t * (np.log(b.T) - np.log(a.T)))
            v = self.gas.R * T / P
            s = self.gas.cp * np.log(T / ref.T) - self.gas.R * np.log(P / ref.P)
            paths.append({"from": a.number, "to": b.number, "P": P, "T": T, "v": v, "s": s})
        return paths


def _make_states(gas: IdealGas, PT_pairs) -> List[State]:
    P1, T1 = PT_pairs[0]
    return [
        State(i + 1, P, T, gas.volume(P, T), gas.entropy(P, T, P1, T1))
        for i, (P, T) in enumerate(PT_pairs)
    ]


def otto(r: float, T1: float = 300.0, P1: float = 100.0, q_in: float = 1800.0,
         gas: IdealGas = AIR) -> CycleResult:
    """Ideal Otto cycle (spark-ignition engine).

    r     compression ratio v1/v2
    q_in  heat added at constant volume, kJ/kg
    """
    if r <= 1:
        raise ValueError("Compression ratio must be greater than 1")
    k, cv = gas.k, gas.cv
    T2 = T1 * r ** (k - 1)
    P2 = P1 * r ** k
    T3 = T2 + q_in / cv
    P3 = P2 * T3 / T2
    T4 = T3 / r ** (k - 1)
    P4 = P3 / r ** k
    q_out = cv * (T4 - T1)
    w_net = q_in - q_out
    states = _make_states(gas, [(P1, T1), (P2, T2), (P3, T3), (P4, T4)])
    mep = w_net / (states[0].v - states[1].v)
    return CycleResult("Otto", states, q_in, q_out, w_net, w_net / q_in,
                       {"MEP [kPa]": mep, "Compression ratio": r}, gas)


def diesel(r: float, rc: float, T1: float = 300.0, P1: float = 100.0,
           gas: IdealGas = AIR) -> CycleResult:
    """Ideal Diesel cycle (compression-ignition engine).

    r   compression ratio v1/v2
    rc  cutoff ratio v3/v2 (heat added at constant pressure)
    """
    if r <= 1:
        raise ValueError("Compression ratio must be greater than 1")
    if not 1 < rc < r:
        raise ValueError("Cutoff ratio must satisfy 1 < rc < r")
    k, cv, cp = gas.k, gas.cv, gas.cp
    T2 = T1 * r ** (k - 1)
    P2 = P1 * r ** k
    T3 = T2 * rc
    P3 = P2
    T4 = T3 * (rc / r) ** (k - 1)
    P4 = P3 * (rc / r) ** k
    q_in = cp * (T3 - T2)
    q_out = cv * (T4 - T1)
    w_net = q_in - q_out
    states = _make_states(gas, [(P1, T1), (P2, T2), (P3, T3), (P4, T4)])
    mep = w_net / (states[0].v - states[1].v)
    return CycleResult("Diesel", states, q_in, q_out, w_net, w_net / q_in,
                       {"MEP [kPa]": mep, "Compression ratio": r, "Cutoff ratio": rc}, gas)


def brayton(rp: float, T3: float = 1400.0, T1: float = 300.0, P1: float = 100.0,
            eta_c: float = 1.0, eta_t: float = 1.0,
            gas: IdealGas = AIR) -> CycleResult:
    """Brayton cycle (gas turbine), ideal or with component efficiencies.

    rp     pressure ratio P2/P1
    T3     turbine inlet temperature, K
    eta_c  compressor isentropic efficiency (1.0 = ideal)
    eta_t  turbine isentropic efficiency (1.0 = ideal)
    """
    if rp <= 1:
        raise ValueError("Pressure ratio must be greater than 1")
    if not (0 < eta_c <= 1 and 0 < eta_t <= 1):
        raise ValueError("Component efficiencies must be in (0, 1]")
    k, cp = gas.k, gas.cp
    exponent = (k - 1) / k
    P2 = P3 = P1 * rp
    P4 = P1
    T2s = T1 * rp ** exponent
    T2 = T1 + (T2s - T1) / eta_c
    T4s = T3 / rp ** exponent
    T4 = T3 - eta_t * (T3 - T4s)
    if T3 <= T2:
        raise ValueError("Turbine inlet temperature must exceed compressor exit temperature")
    w_comp = cp * (T2 - T1)
    w_turb = cp * (T3 - T4)
    q_in = cp * (T3 - T2)
    q_out = cp * (T4 - T1)
    w_net = w_turb - w_comp
    states = _make_states(gas, [(P1, T1), (P2, T2), (P3, T3), (P4, T4)])
    return CycleResult("Brayton", states, q_in, q_out, w_net, w_net / q_in,
                       {"Pressure ratio": rp,
                        "Compressor work": w_comp,
                        "Turbine work": w_turb,
                        "Back work ratio": w_comp / w_turb}, gas)


def otto_efficiency(r: float, k: float = AIR.k) -> float:
    """Closed-form Otto efficiency: 1 - 1/r^(k-1)."""
    return 1 - 1 / r ** (k - 1)


def diesel_efficiency(r: float, rc: float, k: float = AIR.k) -> float:
    """Closed-form Diesel efficiency."""
    return 1 - (1 / r ** (k - 1)) * (rc ** k - 1) / (k * (rc - 1))


def brayton_efficiency(rp: float, k: float = AIR.k) -> float:
    """Closed-form ideal Brayton efficiency: 1 - 1/rp^((k-1)/k)."""
    return 1 - 1 / rp ** ((k - 1) / k)
