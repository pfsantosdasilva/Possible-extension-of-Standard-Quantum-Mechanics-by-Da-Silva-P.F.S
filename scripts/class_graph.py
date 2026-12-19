#!/usr/bin/env python3
"""Generate class.png: the class of information P(H) = tanh[beth (H - aleph)] (paper v2, Sec. 2).

H is the information content in bits, H = sum_f b_f N_f (Eq. 1 of the paper): per atom 3*A*log2(6) + Z bits
(quarks and electrons). P = -1 is the quantum phase, P = +1 the classical phase.

The values of aleph and beth are ILLUSTRATIVE. Current data give only a lower bound: the whole-body interference
experiments of Table 1 of the paper are all quantum, so aleph > 1.4e6 bits (Pedalino et al. 2026). No experiment
yet gives an upper bound.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ALEPH = 5.0e6  # illustrative, bits
BETH = 1.0e-6  # illustrative, 1/bits
LOWER_BOUND = 1.4e6  # bits, Pedalino et al. 2026
# Table 1 of the paper (H from Eq. 1)
EXPERIMENTS = (
    ("C60", 5.9e3),
    ("oligoporphyrins\n>25 kDa", 2.0e5),
    ("Na clusters\n>170 kDa", 1.4e6),
)


def class_fn(h: np.ndarray, aleph: float = ALEPH, beth: float = BETH) -> np.ndarray:
    return np.tanh(beth * (h - aleph))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "class.png")
    args = parser.parse_args()

    h = np.logspace(3, 8, 800)
    fig, ax = plt.subplots(figsize=(6.4, 4.2), facecolor="#0b1220")
    ax.set_facecolor("#0b1220")
    ax.set_xscale("log")
    ax.axvspan(h[0], LOWER_BOUND, color="#f28c28", alpha=0.12, label="excluded for ℵ (all quantum)")
    ax.axvline(LOWER_BOUND, color="#f28c28", linewidth=1.0, linestyle=":")
    ax.plot(h, class_fn(h), color="#7fc3ff", linewidth=2.6, label="P(H), illustrative ℵ, ℶ")
    ax.axhline(0.0, color="#6f7f96", linewidth=0.8, linestyle="--")
    for i, (name, hb) in enumerate(EXPERIMENTS):
        ax.plot([hb], [-1.0], "o", color="#f28c28", zorder=5)
        ax.annotate(name, (hb, -1.0), xytext=(hb, -0.55 + 0.32 * i), color="#f28c28", ha="center", fontsize=8,
                    arrowprops={"arrowstyle": "->", "color": "#f28c28"})
    ax.text(1.3e3, 0.55, "ℵ > 1.4×10⁶ bits (shaded: excluded)\nno upper bound yet", color="#e9eef8", fontsize=8.5)
    ax.text(1.0e7, 0.82, "classical\nP = +1", color="#7fc3ff", fontsize=8.5)
    ax.text(1.3e3, -0.25, "quantum  P = −1", color="#f28c28", fontsize=8.5)
    ax.set_xlabel("information content H (bits)", color="#e9eef8")
    ax.set_ylabel("class P(H)", color="#e9eef8")
    ax.set_title("P(H) = tanh[ℶ (H − ℵ)]   (illustrative ℵ, ℶ)", color="#e9eef8", fontsize=10)
    ax.tick_params(colors="#9aa7bd")
    for spine in ax.spines.values():
        spine.set_color("#334155")
    ax.set_ylim(-1.12, 1.12)
    ax.legend(loc="lower right", facecolor="#111827", edgecolor="#334155", labelcolor="#e9eef8", fontsize=8)
    fig.tight_layout()
    fig.savefig(args.output, dpi=150, facecolor=fig.get_facecolor())
    print(f"wrote {args.output}")


if __name__ == "__main__":
    main()
