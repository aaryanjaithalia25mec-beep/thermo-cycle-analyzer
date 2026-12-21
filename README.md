# Thermodynamic Cycle Analyzer

A Python tool to analyze the three classic air-standard power cycles behind car engines and gas turbines: **Otto** (petrol), **Diesel**, and **Brayton** (gas turbine). Give it a few design parameters and it computes every state point, heat, work and efficiency, and draws the **P-v** and **T-s** diagrams.

![Diesel cycle](images/diesel_cycle.png)

## Features

- Otto, Diesel and Brayton cycles under cold-air-standard assumptions
- Full state table (P, T, v, s) for all four states
- Heat added and rejected, net work, thermal efficiency, mean effective pressure (MEP)
- Brayton cycle with **compressor and turbine isentropic efficiencies** for real-world losses
- Automatic P-v and T-s diagrams
- Parametric study of efficiency vs compression ratio / pressure ratio
- Unit tests that check results against closed-form textbook equations

## Quick start

```bash
git clone https://github.com/aaryanjaithalia25mec-beep/thermo-cycle-analyzer.git
cd thermo-cycle-analyzer
pip install -r requirements.txt

python main.py otto --r 10 --qin 1800
python main.py diesel --r 18 --rc 2
python main.py brayton --rp 12 --T3 1400 --eta-c 0.85 --eta-t 0.88
python main.py compare
```

Plots are saved to the `output/` folder. Add `--show` before the cycle name to open them in a window.

### Example output

```
=== Diesel cycle (Air, cold-air-standard) ===
State     P [kPa]      T [K]   v [m3/kg]  s [kJ/kgK]
    1       100.0      300.0      0.8610      0.0000
    2      5715.2      952.5      0.0478      0.0000
    3      5715.2     1905.1      0.0957      0.6966
    4       263.9      791.6      0.8610      0.6966

Heat added      q_in  =    957.3 kJ/kg
Heat rejected   q_out =    352.9 kJ/kg
Net work        w_net =    604.4 kJ/kg
Thermal efficiency    =    63.13 %
```

### Use it as a library

```python
from thermocycles import otto, plot_cycle

result = otto(r=9.5, T1=300, P1=100, q_in=1600)
print(result.efficiency)
plot_cycle(result, "my_engine.png")
```

## The physics

All cycles use **cold-air-standard** assumptions: air is an ideal gas with constant specific heats (cp = 1.005, cv = 0.718 kJ/kg·K, k = 1.4), combustion is replaced by heat addition, and exhaust by heat rejection.

### Otto cycle (spark-ignition engine)
1→2 isentropic compression · 2→3 constant-volume heat addition · 3→4 isentropic expansion · 4→1 constant-volume heat rejection

$$\eta_{Otto} = 1 - \frac{1}{r^{k-1}}$$

### Diesel cycle (compression-ignition engine)
Heat is added at constant pressure, controlled by the cutoff ratio $r_c = v_3/v_2$.

$$\eta_{Diesel} = 1 - \frac{1}{r^{k-1}} \left[ \frac{r_c^k - 1}{k(r_c - 1)} \right]$$

### Brayton cycle (gas turbine)
1→2 compression · 2→3 constant-pressure heat addition · 3→4 expansion · 4→1 constant-pressure heat rejection

$$\eta_{Brayton,ideal} = 1 - \frac{1}{r_p^{(k-1)/k}}$$

With component losses: $T_2 = T_1 + \frac{T_{2s} - T_1}{\eta_c}$ and $T_4 = T_3 - \eta_t (T_3 - T_{4s})$.

### Entropy
Entropy is measured relative to state 1: $s - s_1 = c_p \ln\frac{T}{T_1} - R \ln\frac{P}{P_1}$

## Key insight

![Efficiency comparison](images/efficiency_comparison.png)

- For the **same compression ratio**, Otto is more efficient than Diesel.
- But diesel engines can run at **much higher compression ratios** (14–22 vs 8–12), because there is no fuel in the cylinder during compression, so there is no knock. That's why diesels are more efficient in practice.
- A larger cutoff ratio (more fuel injected) lowers Diesel efficiency.

## Project structure

```
thermo-cycle-analyzer/
├── thermocycles/
│   ├── gas.py        # ideal-gas properties of air
│   ├── cycles.py     # Otto, Diesel, Brayton calculations
│   └── plotting.py   # P-v, T-s and comparison plots
├── tests/
│   └── test_cycles.py
├── images/           # example plots used in this README
├── main.py           # command-line interface
└── requirements.txt
```

## Running tests

```bash
pip install pytest
python -m pytest
```

## Limitations and next steps

- Constant specific heats: real air's cp rises with temperature, so peak temperatures are overestimated
- Ideal cycles ignore friction, heat loss to cylinder walls, and finite combustion time
- Planned: Dual (mixed) cycle, Rankine steam cycle with real water properties, regenerative Brayton cycle, variable specific heats

## Author

**Aaryan Jaithalia**, Mechanical Engineering, BML Munjal University

## License

MIT, see [LICENSE](LICENSE).
