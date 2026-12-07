"""The ball-and-slice figure of tides_story.html (id fig-slice), drawn from the geometry.

The Earth as a ball, the plane of the page's flat pictures slicing through it, and three rings
around the Earth-Moon line: a small one near P, a small one near R, the largest through Q and S.

    python slice_figure.py            # prints the <svg> block
    python slice_figure.py --test F   # writes a one-figure test page to F

World axes: x along the Earth-Moon line (the Moon at -x), y in the plane of the pictures, z out
of that plane.  Orthographic view, yawed by PSI about z and looking down by PHI.  A point on the
ball faces the viewer when its depth is negative; the far side is drawn dashed.
"""
import math
import sys

R = 100.0                      # the ball's radius, px
CX, CY = 215.0, 150.0          # its center in the viewBox
W, H = 430, 300
PSI, PHI = math.radians(25), math.radians(25)
X_SMALL = 0.88                 # the small rings sit at x = -/+ 0.88 R
INK, EDGE, SEA, GREY = "#1f2937", "#4A5568", "#56B4E9", "#6b7280"


def proj(x, y, z):
    """World point -> (svg x, svg y, depth); depth < 0 is nearer than the center."""
    xr = x * math.cos(PSI) - y * math.sin(PSI)
    yr = x * math.sin(PSI) + y * math.cos(PSI)
    up = z * math.cos(PHI) + yr * math.sin(PHI)
    depth = yr * math.cos(PHI) - z * math.sin(PHI)
    return CX + xr, CY - up, depth


def state(p):
    """'back' (hidden by the ball), 'under' (near side, below the plane of the pictures) or 'front'."""
    return "back" if p[2] >= 0 else ("under" if p[3] < -1e-9 else "front")


def runs(points):
    """Split a closed curve on the ball into (state, [(x, y), ...]) runs."""
    n = len(points)
    st = [state(p) for p in points]
    start = next((i for i in range(n) if st[i] != st[i - 1]), 0)
    out, cur = [], []
    for k in range(n + 1):
        i = (start + k) % n
        if cur and st[i] != st[(i - 1) % n]:
            cur.append(points[i][:2])          # share the crossing point so the runs meet
            out.append((st[(i - 1) % n], cur))
            cur = []
        if k < n:
            cur.append(points[i][:2])
    if len(cur) > 1:
        out.append((st[(start + n - 1) % n], cur))
    return out


def path(pts):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def curve(points, color, width, want):
    """Draw the runs of a curve whose state is in `want`; the 'back' runs are dashed."""
    s = []
    for st, pts in runs(points):
        if st not in want:
            continue
        dash = ' stroke-dasharray="4 4" opacity="0.75"' if st == "back" else ""
        w = width - 1 if st == "back" else width
        s.append(f'<path d="{path(pts)}" fill="none" stroke="{color}" stroke-width="{w}"{dash}/>')
    return "\n  ".join(s)


def ring(x0, n=360):
    """The ring around the Earth-Moon line at x = x0 R."""
    rho = math.sqrt(1 - x0 * x0)
    pts = []
    for k in range(n):
        y, z = R * rho * math.cos(2 * math.pi * k / n), R * rho * math.sin(2 * math.pi * k / n)
        pts.append(proj(R * x0, y, z) + (z,))
    return pts


def slice_circle(n=360):
    return [proj(R * math.cos(2 * math.pi * k / n), R * math.sin(2 * math.pi * k / n), 0) + (0.0,) for k in range(n)]


def text(x, y, s, anchor="middle", size=13, fill=INK, bold=False):
    b = ' font-weight="bold"' if bold else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" fill="{fill}"{b} '
            f'stroke="#fff" stroke-width="4" paint-order="stroke">{s}</text>')


def pointer(start, end, bend):
    """A curved grey pointer from a label (start) to the thing it names (end), arrowhead at end."""
    (x0, y0), (x1, y1) = start, end
    n = math.hypot(x1 - x0, y1 - y0)
    qx, qy = (x0 + x1) / 2 - bend * (y1 - y0) / n, (y0 + y1) / 2 + bend * (x1 - x0) / n
    ux, uy = x1 - qx, y1 - qy                    # the curve's direction where it arrives
    m = math.hypot(ux, uy)
    ux, uy = ux / m, uy / m
    bx, by = x1 - 8 * ux, y1 - 8 * uy            # the arrowhead's base
    return (f'<path d="M{x0:.1f},{y0:.1f} Q{qx:.1f},{qy:.1f} {bx:.1f},{by:.1f}" fill="none" stroke="{GREY}" '
            f'stroke-width="1.2"/>'
            f'<path d="M{x1:.1f},{y1:.1f} L{bx - 3.5 * uy:.1f},{by + 3.5 * ux:.1f} '
            f'L{bx + 3.5 * uy:.1f},{by - 3.5 * ux:.1f} Z" fill="{GREY}"/>')


def svg():
    o = []
    o.append(f'<svg class="diagram" viewBox="0 0 {W} {H}" role="img" aria-label="The Earth as a ball. The flat '
             'circle of our pictures is one slice through it, along the Earth-Moon line. Each point of that circle '
             'stands for a ring around the Earth-Moon line: the rings near P and R are small, and the ring through '
             'Q and S is the largest.">')
    # the ball
    o.append(f'<circle cx="{CX}" cy="{CY}" r="{R}" fill="#E8EEF4" stroke="{EDGE}" stroke-width="1.5"/>')
    # the near parts of the rings below the plane: drawn first, so they are seen through the plane
    for x0 in (-X_SMALL, X_SMALL, 0.0):
        o.append(curve(ring(x0), SEA, 2.5, ("under",)))
    # the plane of the pictures: a square in z = 0, turned so that it reads as a parallelogram
    L, turn = 1.3 * R, math.radians(-20) - PSI
    corners = []
    for sx, sy in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
        x, y = sx * L, sy * L
        corners.append(proj(x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn), 0)[:2])
    o.append(f'<path d="{path(corners)} Z" fill="#F3E3A6" fill-opacity="0.55" stroke="#9ca3af" stroke-width="1.2"/>')
    # the top half of the ball, in front of the far part of the plane
    sc = slice_circle()
    near = [p[:2] for p in sc if p[2] <= 0]
    near.sort(key=lambda p: p[0])
    top = f'M{CX - R:.1f},{CY:.1f} A{R},{R} 0 0 1 {CX + R:.1f},{CY:.1f} L' + " L".join(
        f"{x:.1f},{y:.1f}" for x, y in reversed(near)) + " Z"
    o.append(f'<path d="{top}" fill="#E8EEF4"/>')
    # the cut face: the part of the plane inside the ball, tinted
    o.append(f'<path d="{path([p[:2] for p in sc])} Z" fill="#F3E3A6" fill-opacity="0.5"/>')
    # the outline again above the plane only; below it, the first outline shows through the plane
    o.append(f'<path d="M{CX - R:.1f},{CY:.1f} A{R},{R} 0 0 1 {CX + R:.1f},{CY:.1f}" fill="none" stroke="{EDGE}" '
             f'stroke-width="1.5"/>')
    # the Earth-Moon line: dashed inside the ball and where the ball hides it
    k = 1 / math.hypot(math.cos(PSI), math.sin(PSI) * math.sin(PHI))     # where the line leaves the outline
    a, p_, r_, b_, c = (proj(R * t, 0, 0)[:2] for t in (-1.5, -1, 1, k, 1.6))
    o.append(f'<path d="{path([a, p_])}" stroke="{INK}" stroke-width="1.4"/>')
    o.append(f'<path d="{path([p_, b_])}" stroke="{INK}" stroke-width="1" stroke-dasharray="4 4" opacity="0.75"/>')
    o.append(f'<path d="{path([b_, c])}" stroke="{INK}" stroke-width="1.4"/>')
    ux, uy = (a[0] - p_[0]), (a[1] - p_[1])
    n = math.hypot(ux, uy)
    ux, uy = ux / n, uy / n
    tip = (a[0] + 9 * ux, a[1] + 9 * uy)
    o.append(f'<path d="M{tip[0]:.1f},{tip[1]:.1f} L{a[0] - 4 * uy:.1f},{a[1] + 4 * ux:.1f} '
             f'L{a[0] + 4 * uy:.1f},{a[1] - 4 * ux:.1f} Z" fill="{INK}"/>')
    # the rings and the circle we draw
    for x0 in (-X_SMALL, X_SMALL, 0.0):
        o.append(curve(ring(x0), SEA, 2.5, ("front", "back")))
    o.append(curve(sc, INK, 2.5, ("front", "back")))
    # P, Q, R, S: filled on the near side, hollow on the far side
    for name, (x, y), (dx, dy) in (("P", (-1, 0), (-14, 19)), ("R", (1, 0), (14, -7)),
                                   ("Q", (0, 1), (-13, -6)), ("S", (0, -1), (13, 16))):
        px, py, d = proj(R * x, R * y, 0)
        fill = INK if d < 0 else "#fff"
        o.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.5" fill="{fill}" stroke="{INK}" stroke-width="1.3"/>')
        o.append(text(px + dx, py + dy, name, size=14, bold=True))
    # labels
    o.append(text(tip[0] - 4, tip[1] - 9, "to the Moon", anchor="middle", size=12))
    o.append(text(CX + 2, CY - R - 8, "the largest ring", fill="#2b7bb0"))
    sx, sy, _ = proj(-X_SMALL * R, 0, R * math.sqrt(1 - X_SMALL ** 2))
    o.append(text(sx - 8, sy - 12, "a small ring", anchor="end", fill="#2b7bb0"))
    cx_, cy_, _ = proj(R * math.cos(math.radians(-62)), R * math.sin(math.radians(-62)), 0)
    tx, ty, _ = proj(R * math.cos(math.radians(-75)), R * math.sin(math.radians(-75)), 0)   # clear of every ring
    assert min(math.dist((tx, ty), q[:2]) for x0 in (-X_SMALL, X_SMALL, 0.0) for q in ring(x0)) > 10
    o.append(pointer((cx_ + 50, cy_ + 47), (tx, ty), 10))
    o.append(text(cx_ + 34, cy_ + 60, "the circle we draw", size=13))
    lx, ly = corners[2][0] + 34, corners[2][1] + 12
    o.append(pointer((lx - 22, ly + 41), (lx + 5, ly - 10), -10))
    o.append(text(12, ly + 54, "the plane of our pictures", anchor="start", size=13))
    o.append(text(W - 8, H - 8, "dashed and hollow: hidden by the ball", anchor="end", size=12, fill=GREY))
    o.append("</svg>")
    return "\n  ".join(o[:-1]) + "\n  " + o[-1]


def checks():
    """The drawn rings have the sizes the text claims, and pass through the points it names."""
    big, small = ring(0.0), ring(-X_SMALL)
    q, s = proj(0, R, 0), proj(0, -R, 0)
    assert min(math.dist(p[:2], q[:2]) for p in big) < 0.01 and min(math.dist(p[:2], s[:2]) for p in big) < 0.01
    assert abs(math.sqrt(1 - X_SMALL ** 2) - 0.475) < 0.001          # the small ring: 0.475 of the largest
    assert max(math.hypot(p[0] - CX, p[1] - CY) for p in big + small + slice_circle()) <= R + 1e-6
    assert proj(-R, 0, 0)[2] < 0 and proj(0, -R, 0)[2] < 0           # P and S on the near side
    assert proj(R, 0, 0)[2] > 0 and proj(0, R, 0)[2] > 0             # R and Q on the far side


if __name__ == "__main__":
    checks()
    if len(sys.argv) == 3 and sys.argv[1] == "--test":
        open(sys.argv[2], "w").write(
            '<!doctype html><meta charset="utf-8"><style>body{font:16px -apple-system,Helvetica,Arial,sans-serif;'
            'margin:20px}svg{display:block;width:430px;border:1px solid #e5e7eb;border-radius:8px}</style>' + svg())
    else:
        print(svg())
