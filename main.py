"""Command-line interface.

Examples:
    python main.py otto --r 10 --qin 1800
    python main.py diesel --r 18 --rc 2
    python main.py brayton --rp 12 --T3 1400 --eta-c 0.85 --eta-t 0.88
    python main.py compare
"""

import argparse
import os

from thermocycles import otto, diesel, brayton, plot_cycle, plot_efficiency_comparison


def main():
    parser = argparse.ArgumentParser(description="Analyze air-standard power cycles.")
    parser.add_argument("--out", default="output", help="folder for saved plots")
    parser.add_argument("--show", action="store_true", help="open plot windows")
    sub = parser.add_subparsers(dest="cycle", required=True)

    def add_inlet(p):
        p.add_argument("--T1", type=float, default=300.0, help="inlet temperature [K]")
        p.add_argument("--P1", type=float, default=100.0, help="inlet pressure [kPa]")

    p_otto = sub.add_parser("otto", help="Otto cycle (petrol engine)")
    p_otto.add_argument("--r", type=float, default=10.0, help="compression ratio")
    p_otto.add_argument("--qin", type=float, default=1800.0, help="heat added [kJ/kg]")
    add_inlet(p_otto)

    p_diesel = sub.add_parser("diesel", help="Diesel cycle (diesel engine)")
    p_diesel.add_argument("--r", type=float, default=18.0, help="compression ratio")
    p_diesel.add_argument("--rc", type=float, default=2.0, help="cutoff ratio")
    add_inlet(p_diesel)

    p_bray = sub.add_parser("brayton", help="Brayton cycle (gas turbine)")
    p_bray.add_argument("--rp", type=float, default=12.0, help="pressure ratio")
    p_bray.add_argument("--T3", type=float, default=1400.0, help="turbine inlet temperature [K]")
    p_bray.add_argument("--eta-c", type=float, default=1.0, help="compressor efficiency")
    p_bray.add_argument("--eta-t", type=float, default=1.0, help="turbine efficiency")
    add_inlet(p_bray)

    sub.add_parser("compare", help="plot efficiency vs compression/pressure ratio")

    args = parser.parse_args()
    os.makedirs(args.out, exist_ok=True)

    if args.cycle == "compare":
        path = os.path.join(args.out, "efficiency_comparison.png")
        plot_efficiency_comparison(path, show=args.show)
        print(f"Saved {path}")
        return

    if args.cycle == "otto":
        result = otto(args.r, args.T1, args.P1, args.qin)
    elif args.cycle == "diesel":
        result = diesel(args.r, args.rc, args.T1, args.P1)
    else:
        result = brayton(args.rp, args.T3, args.T1, args.P1, args.eta_c, args.eta_t)

    print(result.summary())
    path = os.path.join(args.out, f"{args.cycle}_cycle.png")
    plot_cycle(result, path, show=args.show)
    print(f"\nSaved {path}")


if __name__ == "__main__":
    main()
