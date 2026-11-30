#!/usr/bin/env python3
"""Draw hurricane_coriolis.pdf for Hurricanes.tex and print the numbers the handout quotes.

Left: the Coriolis parameter f = 2 Omega sin(latitude), with the band of latitudes where most
tropical cyclones form shaded. Right: the tangential speed of air that starts at rest (relative
to the ground) 500 km from the storm's center and is drawn inward with no friction, from
conservation of M = r v + f r^2 / 2, at four latitudes.
Run from this folder: ../../../.venv/bin/python make_figure.py"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OMEGA = 7.292e-5          # rad/s, the Earth's rotation rate (sidereal day)
R0 = 500e3                # m, where the air starts at rest


def f_cor(lat_deg):
    return 2 * OMEGA * np.sin(np.radians(lat_deg))


def v_at(r, lat_deg, r0=R0):
    """Tangential speed at radius r of air that was at rest at r0 (no friction)."""
    f = f_cor(lat_deg)
    return f * (r0 ** 2 - r ** 2) / (2 * r)


fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 3.6))

lat = np.linspace(-60, 60, 601)
ax1.axvspan(5, 20, color="0.82", lw=0)
ax1.axvspan(-20, -5, color="0.82", lw=0)
ax1.axhline(0, color="0.5", lw=0.6)
ax1.plot(lat, f_cor(lat) * 1e5, color="black", lw=1.6)
ax1.set_xlabel("latitude (degrees; north positive)")
ax1.set_ylabel(r"$f = 2\Omega\sin\lambda$  ($10^{-5}$ s$^{-1}$)")
ax1.set_xlim(-60, 60)
ax1.set_xticks(range(-60, 61, 20))
ax1.text(12.5, -11.5, "most\nform\nhere", ha="center", va="bottom", fontsize=8)
ax1.text(-12.5, 6.5, "most\nform\nhere", ha="center", va="bottom", fontsize=8)
ax1.set_title("(a) the Coriolis parameter", fontsize=10)

r = np.linspace(20e3, R0, 500)
ax2.axhspan(33, 70, color="0.88", lw=0)
ax2.text(492, 51, "hurricane-force winds\n(33 m/s) up to the start\nof category 5 (70 m/s)",
         ha="right", va="center", fontsize=8)
for lat_deg, ls in ((20, "-"), (10, "--"), (5, "-."), (1.5, ":")):
    ax2.plot(r / 1e3, v_at(r, lat_deg), ls, color="black", lw=1.5,
             label=rf"$\lambda = {lat_deg:g}^\circ$")
ax2.set_xlabel("distance from the center, $r$ (km)")
ax2.set_ylabel("tangential speed $v$ (m/s)")
ax2.set_xlim(0, 500)
ax2.set_ylim(0, 150)
ax2.legend(frameon=False, fontsize=8, loc="upper center")
ax2.set_title("(b) air drawn in from rest at 500 km, no friction", fontsize=10)

fig.tight_layout()
fig.savefig("hurricane_coriolis.pdf")

if __name__ == "__main__":
    print("f (1e-5 /s):", {L: round(f_cor(L) * 1e5, 2) for L in (0, 1.5, 5, 10, 20, 30, 45, 90)})
    for L in (20, 10, 5, 1.5):
        f = f_cor(L)
        print(f"lat {L}: M = {f * R0 ** 2 / 2:.3g} m^2/s, v(50 km) = {v_at(50e3, L):.1f} m/s,"
              f" M/r = {f * R0 ** 2 / 2 / 50e3:.1f}, f r/2 = {f * 50e3 / 2:.2f}")
    for name, v, rr, L in (("eyewall", 50, 50e3, 20), ("outer storm", 15, 400e3, 20),
                           ("midlatitude low", 10, 1000e3, 45)):
        print(f"Ro {name}: {v / (f_cor(L) * rr):.2f}")
