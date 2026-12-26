"""Echo + NFC stand: one printed part (MJF PA12) that holds the Atom VoiceS3R (Echo) by the M2 hole in its
bottom, and the Unit NFC behind it in one row, both with their top faces (speaker / NFC label) up and level.

y: the row, Echo centre 0, its USB-C and Grove on the front (-y), the NFC behind it turned round, its Grove on the
back end (+y); x: across; z = 0: Echo's bottom.
The Echo: one M2 x 6 pan screw from below; the NFC side's wall behind it keeps it from turning.
The Unit NFC: dropped from above on two posts through its own 4.8 holes, M2 x 8 pan tapping + washer from above
(the same as station print B).
The Grove cable: from the Echo's front down through a notch, along inside the stand (open below between the
bridges; one plug is threaded over the bridges that keep it in), its slack folded under the NFC, out of the back notch up to the NFC.
Writes station/echo_nfc_stand_<REV>_v<VERSION>.stl and, with an argument, the model for the 3D gallery in that folder
(tools/gallery/). The first print was ordered as en10 (JLC3DP, 2026-12-26)."""
import os, sys
import numpy as np
import cadquery as cq
from shapes import box, rbox, cyl_z, union, tri, atom_at, check, ROOT, VER
from m5_cad import stl_tris
from echo_nfc_motion import Motion, PLUG, PLUG_L, resample

REV = 'en10'
ATOM, ATOM_H = 24.0, 16.8
NFC_L, NFC_W, NFC_H = 48.0, 24.0, 8.0                    # official STL
NFC_HOLE_X, NFC_HOLE_Y, NFC_HOLE_D = 8.0, 12.0, 4.8      # from its middle / from its Grove end
GAP = 0.2                                                # the Echo to the wall behind it
T_WALL, T_DECK = 1.8, 2.0
ZB = -7.0                                                # the desk: the cable passes under the Echo's screw
SCREW_A, ATOM_IN, ATOM_DIP = 6.0, 2.7, 0.2               # M2 x 6; into the Echo's hole; its bottom's dip at the hole
WEB = SCREW_A - ATOM_IN - ATOM_DIP                       # the plate under the Echo, over the screw's head
HEAD_H = 1.3
POST_D, PILOT = 4.4, 1.6
SCREW_N, WASHER_D, WASHER_T = 8.0, 6.0, 0.5
CABLE_W, CABLE_T = 5.7, 1.4                              # the four wires, a flat ribbon: 5.7 the user's (2026-12-26), 1.4 a guess
BRIDGE_T = 2.0                                           # wall to wall at the desk's side: they keep the cable in
BRIDGES = ((-12.0, -9.6), (21.0, 27.0), (49.0, 55.0))    # their y; the first on the front edge, under the plate's cut
FRONT_W = 11.0                                           # the front opening
PORT_W, PORT_Y = 11.0, -2.9                              # the plate cut away under the Echo's Grove, up to the screw

h = ATOM / 2
xi = h - T_WALL
Z_NFC = ATOM_H - NFC_H                                   # the two top faces level
yw = h + GAP                                             # the wall behind the Echo
ny0 = h + 0.6
ny1 = ny0 + NFC_L
posts = [(s * NFC_HOLE_X, ny1 - NFC_HOLE_Y) for s in (-1, 1)]

stand = rbox(-h, h, -h, ny1, ZB, Z_NFC, 2.0).cut(box(-h - 1, h + 1, -h - 1, yw, 0, 30))
stand = stand.cut(box(-xi, xi, -h + T_WALL, yw + 0.01, ZB - 1, -WEB))                    # under the Echo
stand = stand.cut(box(-xi, xi, yw, yw + T_WALL + 0.01, ZB - 1, -WEB))                    # and on under the wall
stand = stand.cut(box(-xi, xi, yw + T_WALL, ny1 - T_WALL, ZB - 1, Z_NFC - T_DECK))          # under the NFC
stand = stand.cut(box(-FRONT_W / 2, FRONT_W / 2, -h - 1, -h + T_WALL + 0.01, ZB - 1, -WEB))  # the front notch
stand = stand.cut(box(-PORT_W / 2, PORT_W / 2, -h - 1, PORT_Y, ZB - 1, 1).edges('|Z and >Y').fillet(1.5))
stand = stand.cut(box(-5.5, 5.5, ny1 - T_WALL - 0.01, ny1 + 1, ZB - 1, 5.0))                # the back notch
for y0, y1 in BRIDGES:
    stand = stand.union(box(-xi - 0.01, xi + 0.01, y0, y1, ZB, ZB + BRIDGE_T)
                        .intersect(rbox(-h, h, -h, ny1, ZB, 0, 2.0)))
assert all(y1 <= -4.5 or y0 >= 4.5 for y0, y1 in BRIDGES), "a bridge is in the screwdriver's way"
for x, y in posts:
    stand = stand.union(cyl_z(x, y, POST_D / 2, Z_NFC - 0.01, ATOM_H - 0.3))
    stand = stand.cut(cyl_z(x, y, PILOT / 2, ATOM_H - 0.3 - (SCREW_N - WASHER_T - 0.3) - 0.4, ATOM_H))
stand = stand.cut(cyl_z(0, 0, 1.2, ZB - 1, 1))
assert stand.solids().size() == 1
assert -WEB - HEAD_H - ZB >= CABLE_T + 1, "no room for the cable under the Echo's screw"

# what goes on it
atom = box(-h, h, -h, h, 0, ATOM_H).cut(cyl_z(0, 0, 1.25, -1, 3.0))
nfc = box(-NFC_W / 2, NFC_W / 2, ny0, ny1, Z_NFC, ATOM_H)
for x, y in posts:
    nfc = nfc.cut(cyl_z(x, y, NFC_HOLE_D / 2, 0, 20))
screw_a = cyl_z(0, 0, 1.0, -WEB, -WEB + SCREW_A).union(cyl_z(0, 0, 1.9, -WEB - HEAD_H, -WEB))
screws_n, washers = None, None
for x, y in posts:
    zt = ATOM_H + WASHER_T
    s = cyl_z(x, y, 1.0, zt - SCREW_N, zt).union(cyl_z(x, y, 1.9, zt, zt + HEAD_H))
    w = cyl_z(x, y, WASHER_D / 2, ATOM_H, zt).cut(cyl_z(x, y, 1.1, 0, 30))
    screws_n = s if screws_n is None else screws_n.union(s)
    washers = w if washers is None else washers.union(w)
usb = box(-5.5, 5.5, -h - 16, -h - 0.05, 5.6, 11.4).edges('|Y').fillet(2)
driver = cyl_z(0, 0, 2.0, -45, -WEB - HEAD_H)            # a screwdriver's shaft: checked, not shown
zn = Z_NFC + 4.8                                         # the Unit NFC's Grove
mo = Motion(globals())


def plug_at(pose):
    p = union(*[box(-w, w, u0, u1, v0, v1) for u0, u1, v0, v1, w in PLUG])
    return p.rotate((0, 0, 0), (1, 0, 0), float(np.degrees(pose[2]))).translate((0, float(pose[0]), float(pose[1])))


def ribbon(c, side=None):
    """The cable's middle line and its two edges (less half its thickness), as wires."""
    p = resample(c, 100)
    x = np.zeros(100) if side is None else side(p[:, 0])
    return [cq.Wire.makePolygon([cq.Vector(float(a + o), float(y), float(z)) for a, (y, z) in zip(x, p)])
            for o in (-(CABLE_W - CABLE_T) / 2, 0, (CABLE_W - CABLE_T) / 2)]


def gap(a, b, off=0.0):
    a, b = (v if isinstance(v, list) else [v.val()] for v in (a, b))
    return min(x.distance(y) for x in a for y in b) - off


# as it is when done
plug_a, plug_b, line = plug_at(mo.a_in), plug_at(mo.b_in), mo.final()
bad = check((stand, stand), [('Echo', atom), ('NFC', nfc), ('Echo screw in the stand', screw_a), ('washers', washers),
                             ('USB-C plug', usb), ('screwdriver', driver)])
for n, o in (('Grove plug (Echo)', plug_a), ('Grove plug (NFC)', plug_b)):       # they are in the units' sockets
    bad += check((stand, stand), [(n, o)])
for n, o in (('stand', stand), ('NFC', nfc), ('Echo', atom), ('USB-C plug', usb), ('Echo screw', screw_a)):
    d = gap(ribbon(line), o, CABLE_T / 2)
    print(f'  cable to the {n}: {d:.2f}')
    if d < 0:
        bad.append(f'cable/{n}')
bb = stand.val().BoundingBox()
print(REV, f'{bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} (posts), with the units {ATOM_H - ZB:.1f} high,',
      f'{stand.val().Volume() / 1000:.2f} cm3, web {WEB:.1f}, cable {mo.wire:.0f}, fold {mo.fold:.2f}, interference:', bad or 'none')
stl = os.path.join(ROOT, 'station', f'echo_nfc_stand_{REV}_v{VER}.stl')
cq.exporters.export(stand, stl, tolerance=0.02, angularTolerance=0.1)
cq.exporters.export(stand, stl[:-3] + 'step')


def flat_cable(c):
    """Triangles of the cable where it ends up."""
    p = resample(c, 200)
    t = np.gradient(p, axis=0)
    t /= np.hypot(*t.T)[:, None]
    n = np.stack([-t[:, 1], t[:, 0]], 1) * CABLE_T / 2
    k = np.stack([np.c_[np.full(200, x * CABLE_W / 2), p + s * n] for x, s in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], 1)
    a, b, c, e = k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1]
    return np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3), np.stack([a, c, e], 2).reshape(-1, 3)])


def assembly():
    """Every frame of putting it together, each checked in 3D: what moves against what is there. -> the page's anim, the gaps"""
    top = ZB + BRIDGE_T
    # the stand's middle section; under the bridges and over the plate closed, so the plug goes the cable's way
    rects = [(-h, BRIDGES[0][1], -40, top), (PORT_Y, yw + T_WALL, -WEB, 40), (yw, ny1, Z_NFC - T_DECK, 40),
             (BRIDGES[1][0], BRIDGES[1][1], -40, top), (BRIDGES[1][1], ny1, -40, ZB), (BRIDGES[2][0], BRIDGES[2][1], -40, top),
             (ny1 - T_WALL, ny1, 5.0, 40)]
    fr = []                                              # (moves {key: pose}, cable line, sideways 0..1, what is checked)
    seq = mo.thread(rects)
    seq += mo.tidy(seq[-1])
    ranges = []

    def step(frames):
        ranges.append([len(fr), len(fr) + len(frames) - 1])
        fr.extend(frames)
    step([dict(a=a, b=b, c=c, side=0) for a, b, c in seq])
    hold = dict(a=seq[-1][0], b=seq[-1][1], c=seq[-1][2], side=0)

    def ease(n):
        t = np.linspace(0, 1, n)
        return t * t * (3 - 2 * t)
    step([dict(hold, echo=34 * (1 - t)) for t in ease(36)])
    step([dict(hold, echo=0, side=t) for t in ease(20)] + [dict(hold, echo=0, side=1, screwA=-26 * (1 - t), turn=1) for t in ease(40)]
         + [dict(hold, echo=0, screwA=0, side=1 - t) for t in ease(20)])
    on = dict(hold, echo=0, screwA=0)
    step([dict(on, nfc=30 * (1 - t)) for t in ease(36)])
    on['nfc'] = 0
    step([dict(on, washers=22 * (1 - t), screwN=30 * (1 - t)) for t in ease(40)])
    on.update(washers=0, screwN=0)
    step([dict(on, a=a, b=b, c=c) for a, b, c in mo.insert()] + [dict(on, a=mo.a_in, b=mo.b_in, c=line, usb=-24 * (1 - t)) for t in ease(24)])

    def side(k):
        return lambda y: k * 5.4 * np.clip(np.interp(y, [-9.4, -2.6, 3.0, 19.0], [0, 1, 1, 0]), 0, 1)
    solids = dict(echo=atom, nfc=nfc, screwA=screw_a, washers=washers, screwN=screws_n, usb=usb)
    names = dict(a='プラグ', echo='Echo', nfc='NFC', screwA='ねじ', washers='ワッシャー', screwN='ねじ', usb='USB-C', c='線')
    gaps, hits, prev = [], [], {}
    for i, f in enumerate(fr):
        got = {}
        rb = ribbon(f['c'], side(f['side']) if f['side'] else None)
        for k in 'ab':
            if f[k] != prev.get(k):
                pl = plug_at(f[k])
                d = gap(pl, stand)
                got['a' if k == 'a' else 'b'] = d
                if d <= 0 and pl.intersect(stand).vals() and pl.intersect(stand).val().Volume() > 0.01:
                    hits.append(f'frame {i}: plug {k}/stand')
        if any(f[k] != prev.get(k) for k in ('a', 'b', 'side')):
            got['c'] = gap(rb, stand, CABLE_T / 2)
        for k, o in solids.items():
            if k in f and f[k] != prev.get(k):
                m = o.translate((0, f[k], 0) if k == 'usb' else (0, 0, f[k]))
                against = [stand] + [solids[q] for q in ('echo', 'nfc') if q in f and q != k and f[q] == 0]
                if k in ('screwA', 'screwN'):            # they cut their thread, or run in the Echo's
                    against = [nfc] if k == 'screwN' else [stand]
                for o2 in against:
                    x = m.intersect(o2)
                    if x.vals() and x.val().Volume() > 0.01:
                        hits.append(f'frame {i}: {k} {x.val().Volume():.2f}')
                d = gap(rb, m, CABLE_T / 2)
                if d < 0:
                    hits.append(f'frame {i}: cable/{k} {d:.2f}')
        if f.get('turn'):
            d = gap(rb, driver, CABLE_T / 2)
            got['driver'] = d
            if d < 0:
                hits.append(f'frame {i}: cable/screwdriver {d:.2f}')
        if got.get('c', 1) < 0:
            hits.append(f"frame {i}: cable/stand {got['c']:.2f}")
        gaps.append(got)
        prev = f
    n = len(fr)
    print('  frames', n, 'plug to the stand, smallest %.2f' % min(g['a'] for g in gaps[:ranges[0][1] + 1] if 'a' in g),
          'cable %.2f' % min(g['c'] for g in gaps if 'c' in g), 'screwdriver to the cable %.2f' % min(g['driver'] for g in gaps if 'driver' in g))

    def moved(pose, home):                               # the mesh stands at home; turned about x, then put at pose
        q = pose[2] - home[2]
        c, s = np.cos(q), np.sin(q)
        return [0, round(float(pose[0] - (home[0] * c - home[1] * s)), 2), round(float(pose[1] - (home[0] * s + home[1] * c)), 2), round(float(q), 4)]
    tracks = {'plugA': dict(from_=0, p=[moved(f['a'], mo.a_in) for f in fr]), 'plugB': dict(from_=0, p=[moved(f['b'], mo.b_in) for f in fr])}
    for k in solids:
        k0 = next(i for i, f in enumerate(fr) if k in f)
        p = [[0, round(float(f[k]), 2), 0, 0] if k == 'usb' else [0, 0, round(float(f[k]), 2), 0] for f in fr[k0:]]
        while len(p) > 1 and p[-1] == p[-2]:
            p.pop()
        tracks[k] = dict(from_=k0, p=p)
    ref, shapes, last = [], [], None
    for f in fr:
        key = (id(f['c']), f['side'])
        if key != last:
            q = resample(f['c'], 90)
            x = side(f['side'])(q[:, 0]) if f['side'] else np.zeros(90)
            shapes.append([round(float(v), 2) for v in np.c_[x, q].reshape(-1)])
            last = key
        ref.append(len(shapes) - 1)
    said = [' / '.join(f'{names[k]}と台 {max(g[k], 0):.1f}' for k in ('a', 'c') if k in g) for g in gaps]
    return dict(fps=24, n=n, ranges=ranges, parts={k: {'from': v['from_'], 'p': v['p']} for k, v in tracks.items()},
                cable=dict(key='cable', w=CABLE_W, t=CABLE_T, ref=ref, shapes=shapes), gap=said), hits


if len(sys.argv) > 1:                                    # the 3D gallery's folder (tools/gallery/)
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'gallery'))
    from pack import part, write, index
    t = stl_tris('nfc').reshape(-1, 3).copy()
    t[:, :2] *= -1                                       # its Grove to +y
    t += np.float32([0, (ny0 + ny1) / 2, Z_NFC - t[:, 2].min()])
    parts = [part(k, n, c, s if isinstance(s, np.ndarray) else tri(s, 0), o) for k, n, c, s, o in (
        ('stand', '台(MJF PA12)', '#f0d800', stand, (0, 0, 0)),
        ('echo', 'Echo(Atom VoiceS3R、公式 STL)', '#3a3d40', atom_at(0, 0, 'y-', 0), (0, 0, 34)),
        ('nfc', 'Unit NFC(公式 STL)', '#f4f3ee', t, (0, 0, 34)),
        ('screwA', 'Echo のねじ M2 × 6', '#8c9298', screw_a, (0, 0, -22)),
        ('washers', 'ワッシャー 6 × 0.5', '#b9bec3', washers, (0, 0, 46)),
        ('screwN', 'NFC のねじ M2 × 8', '#8c9298', screws_n, (0, 0, 56)),
        ('cable', 'Grove ケーブル 20 cm(幅 5.7 は実測、通し方はイメージ)', '#c0392b', flat_cable(line), (0, 0, -30)),
        ('plugA', 'Grove プラグ、Echo 側(メーカー図面の寸法: 幅 8.7 + 耳、厚さ 6.2、長さ 7.8)', '#e9e6da', plug_a, (0, 0, -30)),
        ('plugB', 'Grove プラグ、NFC 側', '#e9e6da', plug_b, (0, 0, -30)),
        ('usb', 'USB-C プラグ(イメージ)', '#5b6168', usb, (0, -34, 0)))]
    a0 = ['stand', 'cable', 'plugA', 'plugB']
    a1 = a0 + ['echo']
    a2 = a1 + ['screwA']
    a4 = a2 + ['nfc', 'washers', 'screwN']
    anim, hits = assembly()
    bad += hits
    write(sys.argv[1], 'echo-nfc-stand', 'Echo と NFC の台', '3D 印刷', parts,
          dims=[['台', f'{bb.xlen:.1f} × {bb.ylen:.1f} × {bb.zlen:.1f}(柱の先まで)'],
                ['載せた高さ', f'机から上面まで {ATOM_H - ZB:.1f}(NFC のねじ頭はさらに {WASHER_T + HEAD_H:.1f} 上)'],
                ['Echo の下', f'{-ZB:.1f}'],
                ['線の通り道', f'台の中、裏が開いた溝。Echo の下は高さ {-WEB - ZB:.1f}、NFC の下は高さ {Z_NFC - T_DECK - ZB:.1f}(余りを平たく折り返す)。裏の橋 {len(BRIDGES)} 本(厚さ {BRIDGE_T:.1f})で落ちない'],
                ['Echo の下の板', f'厚さ {WEB:.1f} の平らな板。ねじの頭は裏に出る(机から {-WEB - HEAD_H - ZB:.1f} 上、その下を線が通る)'],
                ['手前の切り欠き', f'Echo の Grove の口の真下。幅 {PORT_W:.1f}、奥行 {PORT_Y + h:.1f}。手前の端の橋との間は {PORT_Y - BRIDGES[0][1]:.1f}。Echo を付ける前にプラグ(ツメ込みの厚さ 6.2)を裏から通す'],
                ['体積', f'約 {stand.val().Volume() / 1000:.1f} cm³'],
                ['ねじ', 'M2 × 6 なべ小ねじ 1(Echo、締めすぎない)、M2 × 8 なべタッピング 2 + ワッシャー 2(NFC)']],
          notes=['寸法は M5Stack 公式 STL の値。現物には当てていない', 'NFC の読み取りの効きは、この置き方では試していない'],
          steps=[['1 線を通す', a0, {'cable': .7, 'plugs': .7}, '奥から入れて橋の上を通し、裏へ出して、手前の切り欠きへ裏から上に通す。余りは中で折り返す', 'right', {'stand': .35}],
                 ['2 Echo を置く', a1, {'echo': 1}, '後ろの壁に当てて置く。USB-C と Grove は手前', 'iso'],
                 ['3 裏からねじ', a2, {'screwA': 1}, '線を横へよけて、M2 × 6 を 1 本。Echo の底の中心の穴へ', 'under', {}],
                 ['4 NFC を挿す', a2 + ['nfc'], {'nfc': 1}, 'Grove の口を奥に向け、NFC 自身の穴 2 つを柱に通して上から落とす', 'iso'],
                 ['5 上からねじ', a4, {'washers': .35, 'screwN': .35}, 'ワッシャーを入れて M2 × 8 を 2 本', 'iso'],
                 ['6 つなぐ', a4 + ['usb'], {'usb': 1}, '両端の Grove を挿し、手前に USB-C を挿す', 'iso']], anim=anim)
    index(sys.argv[1])
if bad:
    raise SystemExit('interference: ' + ', '.join(bad))
