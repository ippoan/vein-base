"""Models for the 3D gallery (tools/gallery/index.html, a private claude.ai artifact): one JSON file a model.

  python3 tools/gallery/pack.py pages OUT          every model of the GitHub Pages previews (site/*/index.html)
  python3 tools/gallery/pack.py stl OUT ID TITLE GROUP part.stl[=name[=#colour]] ...
Both rewrite OUT/models/index.json from the files in OUT/models. A script can call write() itself.

{id, title, group, sub, dims: [[k, v]], notes: [str], parts: [{key, name, color, opacity, off, min, step, q}],
 steps: [[button, [keys shown], {key: how far apart 0..1}, caption, view, {key: opacity}]],
 anim: None, or the steps as one film: {fps, n, ranges: [[first, last] a step], parts: {key: {from, p: [[x, y, z, turn about x]]}},
        cable: {key, w, t, ref: [shape of each frame], shapes: [[x, y, z, ...] middle line]}, gap: [text a frame]}}
q: base64 int16 (x, y, z of three corners a triangle): v = min + (q + 32768) * step, in mm, z up.
off: where the part goes when fully apart."""
import base64, glob, html, json, os, re, struct, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

SITE = 'https://ippoan.github.io/vein-base/'
PAGES = [  # path, id, group, title
    ('station-print-e/', 'print-e', '3D 印刷', '案 E(C6、コの字カバー)'), ('station-print-d/', 'print-d', '3D 印刷', '案 D(C6、閉じた箱)'),
    ('station-print-c/', 'print-c', '3D 印刷', '案 C(一列、DB9 なし)'), ('station-print-b/', 'print-b', '3D 印刷', '案 B(2 列)'),
    ('station-print-a/', 'print-a', '3D 印刷', '案 A(一列)'), ('vein-unit-print/', 'vein-unit-p', '3D 印刷', '指静脈 Unit P'),
    ('fp008-board/', 'fp008-board', '基板', 'FP008 USB 基板'), ('', 'vein-base', '基板', 'vein-base(単体)'),
    ('station-sw130/', 'station-sw130', '既製ケース', 'SW130(タカチ SW-130B)'), ('station-sw75/', 'station-sw75', '既製ケース', 'SW75(タカチ SW-75B)'),
    ('station-sw/', 'station-sw', '既製ケース', 'SW(タカチ SW-85B)'), ('station-pf/', 'station-pf', '既製ケース', 'PF(タカチ PF13-4-9)'),
    ('vein-unit-cs/', 'vein-unit-cs', '既製ケース', '指静脈 Unit(CS75N-B)'), ('vein-unit-sic/', 'vein-unit-sic', '既製ケース', '指静脈 Unit(SIC5-9-2B)'),
    ('station/', 'station', '以前の案', 'Vein Station(印刷筐体)'), ('station-se/', 'station-se', '以前の案', 'Vein Station SE')]
GROUPS = ['3D 印刷', '基板', '既製ケース', '以前の案']


def part(key, name, color, tris, off=(0, 0, 0), opacity=1):
    """tris: numpy float array of x, y, z, three corners a triangle, any shape."""
    import numpy as np
    v = np.asarray(tris, dtype=np.float64).reshape(-1, 3)
    lo, step = v.min(axis=0), max(float((v.max(axis=0) - v.min(axis=0)).max()) / 65535, 1e-6)
    q = np.clip(np.round((v - lo) / step) - 32768, -32768, 32767).astype('<i2')
    return dict(key=key, name=name, color=color, opacity=opacity, off=list(off), min=[round(float(x), 5) for x in lo],
                step=step, q=base64.b64encode(q.tobytes()).decode())


def write(out, id, title, group, parts, sub='', dims=(), notes=(), steps=(), anim=None):
    assert re.fullmatch(r'[a-z0-9-]+', id), id
    os.makedirs(os.path.join(out, 'models'), exist_ok=True)
    p = os.path.join(out, 'models', id + '.json')
    json.dump(dict(id=id, title=title, group=group, sub=sub, dims=list(dims), notes=list(notes), steps=list(steps), anim=anim, parts=parts),
              open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    return p


def index(out):
    rows = []
    for p in glob.glob(os.path.join(out, 'models', '*.json')):
        if os.path.basename(p) != 'index.json':
            m = json.load(open(p, encoding='utf-8'))
            rows.append(dict(id=m['id'], title=m['title'], group=m['group'], bytes=os.path.getsize(p)))
    order = [q[1] for q in PAGES]
    rows.sort(key=lambda r: (GROUPS.index(r['group']) if r['group'] in GROUPS else 9,
                             order.index(r['id']) if r['id'] in order else -1))
    with open(os.path.join(out, 'models', 'index.json'), 'w', encoding='utf-8') as f:
        f.write('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n]\n')
    return rows


def text(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s)).strip()


def from_page(row, out):
    import numpy as np
    path, id, group, title = row
    t = urllib.request.urlopen(SITE + path, timeout=60).read().decode('utf-8')
    model = json.loads(re.search(r'^const MODEL = (.*);$', t, re.M).group(1))
    offs = {k: float(v) for k, v in re.findall(r'(\w+):(-?\d+)', re.search(r'const OFFS = \{(.*?)\}', t).group(1))}
    dims = [[text(k), text(v)] for k, v in re.findall(r'<tr><td>(.*?)</td><td>(.*?)</td></tr>', t, re.S)]
    parts = [part(m['key'], m['label'], m['color'], np.frombuffer(base64.b64decode(m['data']), '<f4'),
                  (0, 0, offs[m['group']]), m['opacity']) for m in model]
    return write(out, id, title, group, parts, sub=SITE + path, dims=dims)


def stl_tris(path):
    import numpy as np
    raw = open(path, 'rb').read()
    n = struct.unpack('<I', raw[80:84])[0]
    assert len(raw) == 84 + 50 * n, f'{path}: not a binary STL'
    return np.frombuffer(raw, np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]), n, 84)['v']


if __name__ == '__main__':
    cmd, out = sys.argv[1:3]
    if cmd == 'pages':
        with ThreadPoolExecutor(6) as ex:
            for f in ex.map(lambda r: from_page(r, out), PAGES):
                print(f, os.path.getsize(f))
    else:
        id, title, group = sys.argv[3:6]
        cols = ['#f0d800', '#7f8a92', '#c0392b', '#2f6fdb', '#f4f3ee']
        ps = []
        for i, a in enumerate(sys.argv[6:]):
            f, name, col = (a.split('=') + ['', ''])[:3]
            ps.append(part(f'p{i}', name or os.path.basename(f), col or cols[i % 5], stl_tris(f)))
        write(out, id, title, group, ps)
    print(len(index(out)), 'models')
