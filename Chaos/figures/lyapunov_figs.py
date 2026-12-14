"""Figures for 317 class 37 (Ch 12, the Lyapunov exponent), made with chaos_day2_explore.ipynb's own solver.

    .venv/bin/python ClassicalMechanics/Chaos/figures/lyapunov_figs.py OUTDIR

Writes into OUTDIR:
  will-w16-w19-run.png   Will's W16/W19 pair (Trajectories, Log separation): gamma = 1.5, 1e-5 rad apart,
                         both from phi(0) = -pi/2, 0 < t < 100 s; the notebook's section 3 defaults.
  will-w17-w18-logsep.png  the Log separation panel alone (W17, W18).
  attractor-2pi.png      Taylor's gamma = 1.105 case (Fig. 12.13: 1e-4 rad apart, from -pi/2): the angles stay
                         within about +-pi, the attractor is about 2 pi wide in phi, and the separation levels off
                         below 2 pi (Taylor's footnote 14, T479).

The setup cell (rates, solve, wrap) is exec'd from the notebook so the pictures are the notebook's numbers.
After the knee the curves are not expected to match Will's Mathematica run wiggle for wiggle: past the horizon
any two solvers disagree, which is the point of the slide.
"""
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", os.environ.get("TMPDIR", "/tmp"))
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

NB = Path(__file__).resolve().parent.parent / "chaos_day2_explore.ipynb"
cells = json.loads(NB.read_text())["cells"]
setup = next("".join(c["source"]) for c in cells if c["cell_type"] == "code" and "def solve" in "".join(c["source"]))
ns = {}
exec(setup.replace("%matplotlib inline", ""), ns)
solve = ns["solve"]

plt.rcParams.update({"font.size": 13, "axes.titlesize": 14})


def pair(gamma, dphi, t_max):
    t, p1, v1 = solve(gamma, -np.pi / 2, t_max)
    _, p2, v2 = solve(gamma, -np.pi / 2 + dphi, t_max)
    return t, p1, v1, p2, v2


def trajectories(ax, t, p1, p2):
    ax.plot(t, p1, "b", lw=0.8, alpha=0.7)
    ax.plot(t, p2, "r", lw=0.8, alpha=0.7)
    ax.set_title("Trajectories")
    ax.set_xlabel("Time (t)")
    ax.set_ylabel("Angle (φ)")


def logsep(ax, t, p1, p2):
    ax.semilogy(t, np.abs(p1 - p2), color="purple", lw=1.5)
    ax.grid(True, alpha=0.5)
    ax.set_title("Log Separation (Slope ~ λ)")
    ax.set_xlabel("Time (t)")
    ax.set_ylabel("Log|δφ|")


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)

    # Will's run (W16-W19)
    t, p1, v1, p2, v2 = pair(1.5, 1e-5, 100)
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4.6))
    trajectories(a, t, p1, p2)
    logsep(b, t, p1, p2)
    fig.tight_layout()
    fig.savefig(out / "will-w16-w19-run.png", dpi=150)
    plt.close(fig)
    fig, b = plt.subplots(figsize=(6.2, 4.6))
    logsep(b, t, p1, p2)
    fig.tight_layout()
    fig.savefig(out / "will-w17-w18-logsep.png", dpi=150)
    plt.close(fig)
    # the same pair in the shape and axis ranges of Will's own picture (his pptx image26.png, 969 x 362),
    # to set ours under his: identical to the knee, different after it
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.69, 3.62))
    with plt.rc_context({"font.size": 10}):
        trajectories(a, t, p1, p2)
        logsep(b, t, p1, p2)
        a.set_ylim(-110, 8)
        b.set_ylim(3e-7, 200)
        b.set_yticks([1e-6, 1e-3, 1])
        fig.tight_layout()
    fig.savefig(out / "ours-like-will.png", dpi=200)
    plt.close(fig)

    # Taylor's 1.105 case: the attractor is about 2 pi wide in phi
    t, p1, v1, p2, v2 = pair(1.105, 1e-4, 200)
    lo, hi = min(p1.min(), p2.min()), max(p1.max(), p2.max())
    fig, (a, c, b) = plt.subplots(1, 3, figsize=(16, 4.8))
    m = t <= 40
    trajectories(a, t[m], p1[m], p2[m])
    for y in (-np.pi, np.pi):
        a.axhline(y, color="k", ls="--", lw=1)
    a.set_yticks([-np.pi, 0, np.pi], ["−π", "0", "π"])
    late = t >= 10
    c.plot(p1[late], v1[late], "b", lw=0.3, alpha=0.5)
    for x in (-np.pi, np.pi):
        c.axvline(x, color="k", ls="--", lw=1)
    vmax = np.abs(v1[late]).max()
    c.annotate("", xy=(hi, 1.12 * vmax), xytext=(lo, 1.12 * vmax),
               arrowprops=dict(arrowstyle="<->", lw=1.5))
    c.text(0, 1.17 * vmax, "about 2π", ha="center", va="bottom")
    c.set_ylim(-1.1 * vmax, 1.35 * vmax)
    c.set_xticks([-np.pi, 0, np.pi], ["−π", "0", "π"])
    c.set_title("Phase space (t > 10)")
    c.set_xlabel("Angle (φ)")
    c.set_ylabel("dφ/dt")
    logsep(b, t[m], p1[m], p2[m])
    b.axhline(2 * np.pi, color="k", ls="--", lw=1)
    b.text(1, 2 * np.pi * 1.25, "2π", va="bottom")
    b.set_ylim(None, 60)
    fig.suptitle("γ = 1.105,  |Δφ(0)| = 10⁻⁴", y=0.99)
    fig.tight_layout()
    fig.savefig(out / "attractor-2pi.png", dpi=150)
    plt.close(fig)
    print(f"1.105: phi from {lo:.2f} to {hi:.2f} rad (width {hi - lo:.2f}; 2 pi = {2 * np.pi:.2f}); "
          f"largest separation {np.abs(p1 - p2).max():.2f} rad")


if __name__ == "__main__":
    main(sys.argv[1])
