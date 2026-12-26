"""M5Stack's official STL for the 3D previews of the station scripts, kept in station/m5_stl/ so that a build fetches
nothing (2026-12-26: a 503 from GitHub failed main's build). Copied unchanged from github.com/m5stack/M5_Hardware (MIT,
station/m5_stl/LICENSE) at commit a240115c94b19ecf647f229c47fa9a8ce46ccdc4, under Products/: CAD gives each file's place.
The preview pages show the meshes, nothing is written back."""
import os
import numpy as np

# file, and which triangles are the assembled copy (each file also holds an exploded copy), by their centres
CAD = {'core': ('K128-SE_CoreS3-SE/Structures/CoreS3-SE.stl', lambda c: c[:, 2] > -30),
       'nfc': ('U216_Unit_NFC/Structures/Unit_NFC.stl', lambda c: c[:, 0] < 15),
       'voice': ('C126-ECHO_Atom_VoiceS3R/Structures/Atom_VoiceS3R.stl', lambda c: c[:, 0] < 15)}
CAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm5_stl')


def stl_tris(key):
    """Triangles (n, 3, 3) of the assembled copy in an official M5Stack STL (binary), in the STL's own coordinates."""
    rel, keep = CAD[key]
    raw = open(os.path.join(CAD_DIR, os.path.basename(rel)), 'rb').read()
    n = int(np.frombuffer(raw, '<u4', 1, 80)[0])
    rec = np.frombuffer(raw, np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]), n, 84)
    t = rec['v']
    return t[keep(t.mean(axis=1))]
