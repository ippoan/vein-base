"""How the Echo + NFC stand goes together, frame by frame (build_echo_nfc_stand.py; the 3D gallery plays it).

The Grove plug is the HY2.0-4P housing's drawing (LCSC C5360446 / C7462714: 7.8 long, 8.7 wide + the rear flange's ears,
2.9 thick, 6.2 with its latch; the user's, 2026-12-26: 9.6 wide, 3.7 thick, by all signs without a latch). Its way through the stand is searched for (y, z and its angle, in the stand's middle section,
CLR all round), not drawn by hand: no way, no page. The flat cable follows the plug's tail; its length is kept."""
import heapq
import numpy as np
from scipy.interpolate import CubicSpline

PLUG_L = 7.8
# u along the plug (nose +), v its thickness (latch -), half its width
# (the latch down on the Echo, whose Grove opens through its bottom, up on the Unit NFC, open on top: their official STL)
PLUG = [(-3.9, 3.9, -1.45, 1.45, 4.35), (-3.9, -3.3, -1.45, 1.85, 5.0), (-3.9, 2.9, -4.35, -1.45, 2.15)]
PLUG_IN = 6.0                                            # how much of it goes in: a guess
CLR = 0.3


def resample(p, n):
    p = np.asarray(p, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    q = np.linspace(0, s[-1], n)
    return np.stack([np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])], 1)


def length(p):
    return float(np.hypot(*np.diff(p, axis=0).T).sum())


def smooth(ctrl, n=160):
    c = np.asarray(ctrl, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T) ** 0.5)]
    return CubicSpline(s, c)(np.linspace(0, s[-1], n))


def bezier(a, da, b, db, h, n=40):
    t = np.linspace(0, 1, n)[:, None]
    a, da, b, db = (np.asarray(v, float) for v in (a, da, b, db))
    return (1 - t) ** 3 * a + 3 * t * (1 - t) ** 2 * (a + h * da) + 3 * t ** 2 * (1 - t) * (b - h * db) + t ** 3 * b


def heading(a):
    return np.array([np.cos(a), np.sin(a)])


def way(rects, start, goal, clr=CLR, dy=0.4, na=36):
    """Shortest way of the plug from start to goal ((y, z, angle)) between the rectangles (y0, y1, z0, z1), nose first."""
    ys, zs, an = np.arange(-24, 72, dy), np.arange(-18, 14, dy), np.arange(na) * 2 * np.pi / na
    Y, Z = np.meshgrid(ys, zs, indexing='ij')
    free = np.ones((len(ys), len(zs), na), bool)
    for k, a in enumerate(an):
        c, s = np.cos(a), np.sin(a)
        for u0, u1, v0, v1, _ in PLUG:
            L, T, um, vm = u1 - u0 + 2 * clr, v1 - v0 + 2 * clr, (u0 + u1) / 2, (v0 + v1) / 2
            cy, cz = Y + um * c - vm * s, Z + um * s + vm * c
            for y0, y1, z0, z1 in rects:
                hy, hz, ey, ez = (y1 - y0) / 2, (z1 - z0) / 2, cy - (y0 + y1) / 2, cz - (z0 + z1) / 2
                free[:, :, k] &= ((np.abs(ey) > hy + L / 2 * abs(c) + T / 2 * abs(s)) | (np.abs(ez) > hz + L / 2 * abs(s) + T / 2 * abs(c))
                                  | (np.abs(ey * c + ez * s) > L / 2 + hy * abs(c) + hz * abs(s))
                                  | (np.abs(-ey * s + ez * c) > T / 2 + hy * abs(s) + hz * abs(c)))

    def cell(p):
        return int(round((p[0] - ys[0]) / dy)), int(round((p[1] - zs[0]) / dy)), int(round(p[2] / (2 * np.pi) * na)) % na
    s0, g0 = cell(start), cell(goal)
    assert free[s0] and free[g0]
    cost, prev, heap, u = {s0: 0}, {}, [(0, s0)], None
    moves = [(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if i or j or k]
    while heap:
        d, u = heapq.heappop(heap)
        if u == g0:
            break
        if d > cost[u]:
            continue
        ca, sa = np.cos(an[u[2]]), np.sin(an[u[2]])
        for i, j, k in moves:
            v = (u[0] + i, u[1] + j, (u[2] + k) % na)
            if not (0 <= v[0] < len(ys) and 0 <= v[1] < len(zs)) or not free[v]:
                continue
            m = (i * i + j * j) ** 0.5 * dy
            c = d + m + 1.0 * (m - (i * ca + j * sa) * dy) + 0.35 * abs(k)     # sideways and turning cost more
            if c < cost.get(v, 1e9):
                cost[v], prev[v] = c, u
                heapq.heappush(heap, (c, v))
    if u != g0:
        raise SystemExit('the plug does not pass through the stand')
    p = [u]
    while p[-1] != s0:
        p.append(prev[p[-1]])
    p = np.array([(ys[i], zs[j], an[k]) for i, j, k in p[::-1]])
    p[:, 2] = np.unwrap(p[:, 2])
    k = np.ones(5) / 5                                   # the grid's steps smoothed; checked again in 3D afterwards
    q = np.pad(p, ((2, 2), (0, 0)), mode='edge')
    return np.stack([np.convolve(q[:, i], k, 'valid') for i in range(3)], 1)


class Motion:
    """g: the numbers of build_echo_nfc_stand.py."""
    def __init__(self, g, wire=178.0):
        self.g, self.wire = g, wire
        h, ny1, zn = g['h'], g['ny1'], g['zn']
        self.top = g['ZB'] + g['BRIDGE_T']
        self.z1 = self.top + g['CABLE_T'] / 2 + 0.5
        self.zs = -g['WEB'] - g['HEAD_H'] - g['CABLE_T'] / 2 - 0.45
        self.front, self.back = np.array([-h, self.z1]), np.array([ny1, self.z1 + 7.2])
        self.a_in, self.a_out = (-h + PLUG_IN - PLUG_L / 2, 3.0, 0.0), (-h - 2.5 - PLUG_L / 2, 3.0, 0.0)
        self.b_in, self.b_out = (ny1 - PLUG_IN + PLUG_L / 2, zn, np.pi), (ny1 + 2.5 + PLUG_L / 2, zn, np.pi)

    def under(self):
        z1, zs = self.z1, self.zs
        return [(-12, z1), (-9.6, z1 - .1), (-5, -4.8), (-1.5, zs), (2.5, zs), (8, zs + .1), (14, -4.7), (21, z1), (27, z1)]

    def inside(self, a):
        """The cable in the stand from its front edge to the back one: a = 0 straight, 1 folded all the way forward."""
        z1, z2, z3 = self.z1, self.z1 + 3.7, self.z1 + 7.2
        yl = 46 - (46 - 15.4) * max(a - 0.15, 0) / 0.85
        fold = smooth(self.under() + [(38, z1), (53.4, z1), (56.8, (z1 + z2) / 2), (53.4, z2), ((53.4 + yl + 3.4) / 2, z2), (yl + 3.4, z2),
                                      (yl, (z2 + z3) / 2), (yl + 3.4, z3), ((55 + yl + 3.4) / 2, z3), (55, z3), tuple(self.back)], 500)
        if a >= 0.15:
            return fold
        line = smooth(self.under() + [(38, z1 + 1.6), (49, z1 + 4.6), tuple(self.back)], 500)
        t = a / 0.15
        return (1 - t) * resample(line, 400) + t * resample(fold, 400)

    def ends(self, a_pose, b_pose, inner):
        e0, e1 = inner[0], inner[-1]
        ta, tb = (np.array(p[:2]) - PLUG_L / 2 * heading(p[2]) for p in (a_pose, b_pose))
        ha, hb = (min(5.0 if abs(np.cos(p[2]) - s) > .3 else 99, .33 * np.hypot(*(t - e)) + (3.0 if abs(np.cos(p[2]) - s) > .3 else 0))
                  for p, t, e, s in ((a_pose, ta, e0, -1), (b_pose, tb, e1, 1)))
        fa = bezier(e0, (-1, 0), ta, heading(a_pose[2]), ha)[::-1]
        fb = bezier(e1, (1, 0), tb, heading(b_pose[2]), hb)
        return np.concatenate([fa[:-1], inner, fb[1:]])

    def held(self, a_pose, b_pose):
        """The cable between two plugs, its slack folded inside."""
        lo, hi = 0.0, 1.0
        assert length(self.ends(a_pose, b_pose, self.inside(1.0))) >= self.wire, 'too much cable for the fold'
        assert length(self.ends(a_pose, b_pose, self.inside(0.0))) <= self.wire, 'the cable is too short'
        for _ in range(22):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if length(self.ends(a_pose, b_pose, self.inside(m))) < self.wire else (lo, m)
        self.fold = hi
        return self.ends(a_pose, b_pose, self.inside(hi))

    def final(self):
        return self.held(self.a_in, self.b_in)

    def thread(self, rects, n=130):
        """Frames (plug A, plug B, cable): in at the back, over the bridges, out below, up through the cut, out in front."""
        w = way(rects, (68, 0, np.pi), (-20, 0.8, np.pi))
        w = np.concatenate([np.stack([np.linspace(76, w[0, 0], 12), np.full(12, w[0, 1]), np.full(12, w[0, 2])], 1)[:-1], w,
                            np.stack([np.linspace(w[-1, 0], -28, 14), np.full(14, w[-1, 1]), np.full(14, w[-1, 2])], 1)[1:]])
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(w[:, :2], axis=0).T) + 1.2 * np.abs(np.diff(w[:, 2])))]
        w = np.stack([np.interp(np.linspace(0, s[-1], n), s, w[:, i]) for i in range(3)], 1)
        fine = np.stack([np.interp(np.linspace(0, n - 1, n * 8), np.arange(n), w[:, i]) for i in range(3)], 1)
        tails = fine[:, :2] - PLUG_L / 2 * np.stack([np.cos(fine[:, 2]), np.sin(fine[:, 2])], 1)
        out = []
        for i in range(n):
            j = int(round(i * (n * 8 - 1) / (n - 1)))
            trace = np.concatenate([tails[:j + 1][::-1], [[tails[0, 0] + 400, tails[0, 1]]]])
            s = np.r_[0, np.cumsum(np.hypot(*np.diff(trace, axis=0).T))]
            cut = trace[s < self.wire]
            k = len(cut)
            e = trace[k - 1] + (trace[k] - trace[k - 1]) * (self.wire - s[k - 1]) / (s[k] - s[k - 1])
            cable = np.concatenate([cut, [e]])
            d = cable[-1] - trace[max(k - 1, 0)] if k == len(trace) else trace[k] - trace[k - 1]
            ang = np.arctan2(d[1], d[0])
            out.append((tuple(w[i]), (*(e + PLUG_L / 2 * heading(ang)), ang), cable))
        return out

    def tidy(self, last, n1=36, n2=56):
        """Plug A turned back towards the Echo's port, the cable drawn up inside, then its slack fed in and plug B turned."""
        def ease(t):
            return t * t * (3 - 2 * t)
        a0, b0, c0 = last
        c0 = c0[int(np.argmax(c0[:, 0] > -12)):]
        c0 = c0[:int(np.argmax(c0[:, 0] > self.back[0]))]

        def pieces(c, nodes):                            # each opening's crossing keeps its place between old and new
            k = [0] + [int(np.argmin(np.hypot(*(c - q).T))) for q in nodes] + [len(c) - 1]
            assert k == sorted(k), k
            return np.concatenate([resample(c[a:b + 1], 140) for a, b in zip(k, k[1:])])
        old = pieces(c0, [c0[int(np.argmin(np.abs(c0[:, 1] + 4.4) + 9 * (c0[:, 0] > 5)))],
                          c0[int(np.argmin(np.abs(c0[:, 1] + 3.9) + 9 * (c0[:, 0] < 10)))]])
        new = pieces(self.inside(0.0), [(-6.5, -4.4), (17.5, -4.3)])
        out = []
        for t in ease(np.linspace(0, 1, n1 + 1)[1:]):
            y = a0[0] + (self.a_out[0] - a0[0]) * t
            pa = (y, a0[1] + (self.a_out[1] - a0[1]) * t + 5.0 * np.sin(np.pi * t), a0[2] + (0 - a0[2]) * t)
            inner = (1 - t) * old + t * new
            e = inner[-1]
            rest = self.wire - length(self.ends(pa, (e[0] + PLUG_L / 2 + .01, e[1], 0.0), inner))
            pb = (e[0] + rest + PLUG_L / 2, e[1], 0.0)
            out.append((pa, pb, self.ends(pa, pb, inner)))
        pb0 = out[-1][1]
        for t in ease(np.linspace(0, 1, n2 + 1)[1:]):
            pb = (pb0[0] + (self.b_out[0] - pb0[0]) * t, pb0[1] + (self.b_out[1] - pb0[1]) * t + 7 * np.sin(np.pi * t), np.pi * t)
            out.append((self.a_out, pb, self.held(self.a_out, pb)))
        return out

    def insert(self, n=36):
        out = []
        for t in np.linspace(0, 1, n + 1)[1:]:
            pa, pb = (tuple(np.array(o) + (np.array(i) - np.array(o)) * t) for o, i in ((self.a_out, self.a_in), (self.b_out, self.b_in)))
            out.append((pa, pb, self.held(pa, pb)))
        return out
