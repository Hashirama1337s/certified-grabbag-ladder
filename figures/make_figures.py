"""make_figures.py -- draw the release figures from data shipped in this repository (no hand-typed numbers).

Run from anywhere:  python figures/make_figures.py   (run tools/make_atlas.py first)
Writes figures/ladder.svg and figures/zero_error_counts.svg. Python 3.11 + matplotlib; reads data/atlas.json only.
"""
import json
import logging
import os
from decimal import Decimal

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
A = json.load(open(os.path.join(ROOT, "data", "atlas.json"), encoding="utf-8"))

BG, BORDER, GRID, AX, TXT = "#1c2026", "#2f353d", "#22272e", "#9aa4ae", "#e8edf2"
CAT = ["#3987e5", "#d95926", "#199e70", "#c98500"]
plt.rcParams.update({"svg.fonttype": "none", "font.family": ["Segoe UI", "Helvetica", "Arial", "sans-serif"],
                     "font.size": 11, "text.color": TXT, "axes.labelcolor": TXT, "xtick.color": AX,
                     "ytick.color": AX, "axes.edgecolor": BORDER, "figure.facecolor": BG, "axes.facecolor": BG,
                     "svg.hashsalt": "grabbag-ladder"})


def f(s):
    return float(Decimal(s))


def style(ax):
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_color(BORDER)


def save(fig, name):
    fig.savefig(os.path.join(HERE, name), format="svg", facecolor=BG, metadata={"Date": None})
    plt.close(fig)


def ladder():
    """Certified brackets for the Shannon capacity with and without feedback (K = 2), M = 1..9, and the exact
    zero-error capacities with and without feedback (known start)."""
    Ms = list(range(1, 10))
    fig, ax = plt.subplots(figsize=(9, 5.4), dpi=100)
    style(ax)
    series = [
        ("Shannon capacity, with feedback (certified bracket)", A["fb_floor"], A["fb_ceiling"], CAT[0], -0.09),
        ("Shannon capacity, no feedback (certified bracket)", A["nofb_floor"]["K2"], A["nofb_ceiling"]["K2"], CAT[1], 0.09),
    ]
    for label, lo, hi, col, dx in series:
        x = [M + dx for M in Ms]
        a = [f(lo[str(M)]["value"]) for M in Ms]
        b = [f(hi[str(M)]["value"]) for M in Ms]
        ax.vlines(x, a, b, color=col, linewidth=7, alpha=0.85, label=label)
        ax.plot(x, a, linestyle="none", marker="_", markersize=14, color=col)
        ax.plot(x, b, linestyle="none", marker="_", markersize=14, color=col)
    z = A["zero_error"]["C0F_by_M"]
    ax.plot(Ms, [f(z[str(M)]["round_down"]) for M in Ms], color=CAT[2], marker="o", markersize=7, linewidth=2,
            label="zero-error capacity, with feedback: log2 lambda_M (proved)")
    ax.plot(Ms, [1 / (M + 1) for M in Ms], color=CAT[3], marker="s", markersize=6, linewidth=2, linestyle="--",
            label="zero-error capacity, no feedback: 1/(M+1) (Ahlswede-Kaspi 1987)")
    ax.set_xticks(Ms)
    ax.set_xlabel("balls kept in the bag, M")
    ax.set_ylabel("bits per use")
    ax.set_ylim(0.08, 0.76)
    ax.set_title("Every rung lower than the one before: certified brackets for bags of 1 to 9 balls",
                 fontsize=12, color=TXT)
    m8 = A["steps"]["fb_step"]["8"]
    ax.annotate("narrowest gap, 8 to 9 balls with feedback:\nfloor at M = 8 exceeds ceiling at M = 9 by %s bit" % m8[:7],
                xy=(8.6, f(A["fb_floor"]["8"]["value"]) - 0.004), xytext=(5.3, 0.50), color=AX, fontsize=10,
                arrowprops=dict(arrowstyle="->", color=AX, lw=1))
    leg = ax.legend(loc="upper right", frameon=True, fontsize=9.5)
    leg.get_frame().set_facecolor(BG)
    leg.get_frame().set_edgecolor(BORDER)
    fig.tight_layout()
    save(fig, "ladder.svg")


def zero_error_counts():
    """M = 4: the exact number of messages N(T) that T uses can carry with zero error and feedback, against the
    proved bounds lambda^(T-4) <= N(T) <= lambda^T; T = 19..24 were sealed predictions."""
    z = A["zero_error"]["4"]["N_T"]
    lam = 2 ** f(A["zero_error"]["C0F_by_M"]["4"]["round_down"])
    T = sorted(int(t) for t in z)
    N = [z[str(t)] for t in T]
    fig, ax = plt.subplots(figsize=(9, 5.0), dpi=100)
    style(ax)
    ax.set_yscale("log", base=2)
    ax.plot(T, [lam ** t for t in T], color=AX, linewidth=1.5, linestyle="--", label="proved bounds lambda^(T-4) and lambda^T")
    ax.plot(T, [lam ** (t - 4) for t in T], color=AX, linewidth=1.5, linestyle="--")
    pre = [(t, n) for t, n in zip(T, N) if t <= 18]
    sealed = [(t, n) for t, n in zip(T, N) if t >= 19]
    ax.plot([p[0] for p in pre], [p[1] for p in pre], linestyle="none", marker="o", markersize=8, color=CAT[0],
            label="exact game values, T = 1..18")
    ax.plot([p[0] for p in sealed], [p[1] for p in sealed], linestyle="none", marker="D", markersize=9, color="#39ff14",
            label="sealed predictions T = 19..24, confirmed by an independent solver")
    for t, n in sealed[-2:]:
        ax.annotate(str(n), xy=(t, n), xytext=(t - 0.9, n * 1.35), color=TXT, fontsize=10)
    ax.set_xlabel("channel uses, T")
    ax.set_ylabel("messages sent with zero error, N(T) (log scale)")
    ax.set_title("Four balls in the bag, feedback on: N(T) grows like (2^(1/3))^T", fontsize=12, color=TXT)
    leg = ax.legend(loc="upper left", frameon=True, fontsize=9.5)
    leg.get_frame().set_facecolor(BG)
    leg.get_frame().set_edgecolor(BORDER)
    fig.tight_layout()
    save(fig, "zero_error_counts.svg")


def pocket_tower():
    """Schematic (no data): Corollary H, the M-ball bag as a clean wire followed by one-ball pockets with coins
    1/2, 1/3, ..., 1/(M+1). Drawn for M = 3, with the general last stage indicated."""
    from matplotlib.patches import FancyBboxPatch
    fig, ax = plt.subplots(figsize=(9, 3.1), dpi=100)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3)
    ax.axis("off")
    y = 1.45
    ax.annotate("", xy=(9.75, y), xytext=(0.2, y), arrowprops=dict(arrowstyle="->", color=AX, lw=2))
    ax.text(0.25, y + 0.35, "ball in", color=TXT, fontsize=10)
    ax.text(9.2, y + 0.35, "ball out", color=TXT, fontsize=10)
    ax.text(1.2, y - 0.45, "clean wire", color=AX, fontsize=10, ha="center")
    stages = [("1/2", CAT[0]), ("1/3", CAT[1]), ("1/4", CAT[2]), ("1/(M+1)", CAT[3])]
    xs = [2.7, 4.35, 6.0, 8.15]
    for (p, col), x in zip(stages, xs):
        ax.add_patch(FancyBboxPatch((x - 0.55, y - 0.45), 1.1, 0.9, boxstyle="round,pad=0.05", facecolor=BG,
                                    edgecolor=col, linewidth=2, zorder=3))
        ax.text(x, y + 0.05, "pocket", color=TXT, fontsize=10, ha="center", va="center", zorder=4)
        ax.text(x, y - 0.62, "swap chance\n" + p, color=col, fontsize=9.5, ha="center", va="top")
    ax.text(7.07, y + 0.12, "...", color=TXT, fontsize=14, ha="center", va="center")
    ax.text(5.0, 2.65, "A bag of M balls = a clean wire followed by M one-ball pockets", color=TXT, fontsize=12,
            ha="center")
    ax.text(5.0, 0.05, "one pocket with a fair coin (M = 1) is Blackwell's trapdoor channel", color=AX, fontsize=10,
            ha="center")
    save(fig, "pocket_tower.svg")


if __name__ == "__main__":
    ladder()
    zero_error_counts()
    pocket_tower()
    print("wrote figures/ladder.svg, figures/zero_error_counts.svg and figures/pocket_tower.svg")
