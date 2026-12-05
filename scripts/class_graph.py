#!/usr/bin/env python3
"""Generate class.png: the class of information C(H) = 1 / (1 + exp(-beth (H - aleph))).

H is the Shannon entropy (nats) of the normalised mode occupations p_k = <n_k>/<N>,
computed in the natural-orbital basis. For N fermions, H >= ln N.
The values of aleph and beth are ILLUSTRATIVE. Current data only bound aleph roughly between
H(16 ug sapphire crystal put in a quantum superposition, Bild et al. 2023) ~ 44 nats and
H(100 g apple, assumed classical) ~ 60 nats.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ALEPH = 52.0  # illustrative, nats
BETH = 0.5  # illustrative, 1/nats
H_CRYSTAL = float(np.log(1.44e19))  # ~44.1 nats, estimate
H_APPLE = float(np.log(9.37e25))  # ~59.8 nats, estimate


def class_fn(h: np.ndarray, aleph: float = ALEPH, beth: float = BETH) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-beth * (h - aleph)))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "class.png")
    args = parser.parse_args()

    h = np.linspace(30, 75, 600)
    fig, ax = plt.subplots(figsize=(6.4, 4.2), facecolor="#0b1220")
    ax.set_facecolor("#0b1220")
    ax.axvspan(H_CRYSTAL, H_APPLE, color="#a855f7", alpha=0.16, label="allowed window for ℵ")
    ax.plot(h, class_fn(h), color="#7fc3ff", linewidth=2.6, label="C(H)")
    ax.axhline(0.5, color="#6f7f96", linewidth=0.8, linestyle="--")
    ax.plot([H_CRYSTAL], [class_fn(np.array([H_CRYSTAL]))[0]], "o", color="#f28c28")
    ax.annotate("16 µg crystal\n(quantum)", (H_CRYSTAL, 0.02), xytext=(33, 0.35), color="#f28c28",
                arrowprops={"arrowstyle": "->", "color": "#f28c28"}, fontsize=9)
    ax.plot([H_APPLE], [class_fn(np.array([H_APPLE]))[0]], "o", color="#1967d2")
    ax.annotate("100 g apple\n(classical)", (H_APPLE, 0.98), xytext=(63, 0.62), color="#7fc3ff",
                arrowprops={"arrowstyle": "->", "color": "#7fc3ff"}, fontsize=9)
    ax.set_xlabel("information content H (nats)", color="#e9eef8")
    ax.set_ylabel("class C(H)", color="#e9eef8")
    ax.set_title("C(H) = 1 / (1 + exp[−ℶ (H − ℵ)])   (illustrative ℵ, ℶ)",
                 color="#e9eef8", fontsize=10)
    ax.tick_params(colors="#9aa7bd")
    for spine in ax.spines.values():
        spine.set_color("#334155")
    ax.set_ylim(-0.05, 1.05)
    ax.legend(loc="lower right", facecolor="#111827", edgecolor="#334155", labelcolor="#e9eef8", fontsize=8)
    fig.tight_layout()
    fig.savefig(args.output, dpi=150, facecolor=fig.get_facecolor())
    print(f"wrote {args.output}")


if __name__ == "__main__":
    main()
