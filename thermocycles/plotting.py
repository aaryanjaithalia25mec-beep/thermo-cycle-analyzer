"""P-v and T-s diagrams plus parametric efficiency plots."""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .cycles import CycleResult, otto_efficiency, diesel_efficiency, brayton_efficiency

COLORS = ["#2563eb", "#dc2626", "#16a34a", "#d97706"]


def plot_cycle(result: CycleResult, filename: str = None, show: bool = False):
    """Draw P-v and T-s diagrams side by side for one cycle."""
    fig, (ax_pv, ax_ts) = plt.subplots(1, 2, figsize=(12, 5))
    for i, path in enumerate(result.process_paths()):
        label = f"{path['from']} -> {path['to']}"
        ax_pv.plot(path["v"], path["P"], color=COLORS[i], lw=2, label=label)
        ax_ts.plot(path["s"], path["T"], color=COLORS[i], lw=2, label=label)

    for st in result.states:
        ax_pv.plot(st.v, st.P, "ko", ms=5)
        ax_pv.annotate(str(st.number), (st.v, st.P), textcoords="offset points",
                       xytext=(6, 6), fontsize=11, weight="bold")
        ax_ts.plot(st.s, st.T, "ko", ms=5)
        ax_ts.annotate(str(st.number), (st.s, st.T), textcoords="offset points",
                       xytext=(6, 6), fontsize=11, weight="bold")

    ax_pv.set_xlabel("Specific volume v [m³/kg]")
    ax_pv.set_ylabel("Pressure P [kPa]")
    ax_pv.set_title("P-v diagram")
    ax_ts.set_xlabel("Specific entropy s [kJ/kg·K]")
    ax_ts.set_ylabel("Temperature T [K]")
    ax_ts.set_title("T-s diagram")
    for ax in (ax_pv, ax_ts):
        ax.grid(alpha=0.3)
        ax.legend(title="Process")

    fig.suptitle(f"{result.name} cycle  |  efficiency = {result.efficiency * 100:.1f} %  |  "
                 f"w_net = {result.w_net:.0f} kJ/kg", fontsize=13)
    fig.tight_layout()
    if filename:
        fig.savefig(filename, dpi=130)
    if show:
        plt.show()
    plt.close(fig)


def plot_efficiency_comparison(filename: str = None, show: bool = False,
                               cutoff_ratios=(1.5, 2.0, 3.0)):
    """Efficiency vs compression ratio (Otto, Diesel) and pressure ratio (Brayton)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    r = np.linspace(2, 24, 200)
    ax1.plot(r, otto_efficiency(r) * 100, lw=2.5, color=COLORS[0], label="Otto")
    for i, rc in enumerate(cutoff_ratios):
        valid = r > rc
        ax1.plot(r[valid], diesel_efficiency(r[valid], rc) * 100, lw=2,
                 ls="--", color=COLORS[1 + i % 3], label=f"Diesel, rc = {rc}")
    ax1.axvspan(8, 12, color=COLORS[0], alpha=0.08)
    ax1.text(10, 12, "typical\npetrol", ha="center", fontsize=9)
    ax1.axvspan(14, 22, color=COLORS[1], alpha=0.08)
    ax1.text(18, 12, "typical\ndiesel", ha="center", fontsize=9)
    ax1.set_xlabel("Compression ratio r")
    ax1.set_ylabel("Thermal efficiency [%]")
    ax1.set_title("Piston engines")
    ax1.set_ylim(0, 75)

    rp = np.linspace(2, 40, 200)
    ax2.plot(rp, brayton_efficiency(rp) * 100, lw=2.5, color=COLORS[2], label="Ideal Brayton")
    ax2.set_xlabel("Pressure ratio rp")
    ax2.set_ylabel("Thermal efficiency [%]")
    ax2.set_title("Gas turbines")
    ax2.set_ylim(0, 75)

    for ax in (ax1, ax2):
        ax.grid(alpha=0.3)
        ax.legend()
    fig.suptitle("How compression affects efficiency (cold-air-standard, k = 1.4)", fontsize=13)
    fig.tight_layout()
    if filename:
        fig.savefig(filename, dpi=130)
    if show:
        plt.show()
    plt.close(fig)
