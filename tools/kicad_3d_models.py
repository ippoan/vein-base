"""Write a copy of a board whose 3D models point at the KiCad library STEPs kept in pcb/kicad_3d/, so that
`kicad-cli pcb export step` puts the parts in (the CI has no KiCad 3D model package; without this the STEP is the bare
board). Nothing is fetched: a model that is not there fails the build, but for those the library does not have (NONE).
    python3 tools/kicad_3d_models.py BOARD.kicad_pcb OUT_DIR    # -> OUT_DIR/<board>_3d.kicad_pcb
Plain python (no pcbnew). The files are kicad-packages3D's, unchanged, at its KiCad 7 tag (7.0.0), CC BY-SA 4.0 with
KiCad's exception (pcb/kicad_3d/LICENSE.md): https://gitlab.com/kicad/libraries/kicad-packages3D/-/raw/7.0.0/<path>.step
"""
import os, re, sys

LIB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'pcb', 'kicad_3d')
NONE = {'Connector_USB.3dshapes/USB_C_Receptacle_HRO_TYPE-C-31-M-12'}    # build_3d.py draws it as a box

board, out = sys.argv[1], os.path.abspath(sys.argv[2])
os.makedirs(out, exist_ok=True)
src = open(board, encoding='utf-8').read()
pat = re.compile(r'\$\{KICAD\d_3DMODEL_DIR\}/([^"]+)\.(?:wrl|step)')
got, missing = {}, []
for path in sorted(set(pat.findall(src))):
    p = os.path.join(LIB, path + '.step')
    if os.path.exists(p):
        got[path] = p
        print('3D model:', path)
    elif path in NONE:
        print('no 3D model in the library:', path)
    else:
        missing.append(path)
if missing:
    raise SystemExit('add to pcb/kicad_3d/ (see the docstring): ' + ', '.join(missing))
dst_board = os.path.join(out, os.path.basename(board).replace('.kicad_pcb', '_3d.kicad_pcb'))
open(dst_board, 'w', encoding='utf-8').write(pat.sub(lambda m: got.get(m.group(1), m.group(0)), src))
print('wrote', dst_board)
