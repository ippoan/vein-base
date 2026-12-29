"""Vein Station print D's board (station_board_print_d): print B's successor without the vein module, an
ESP32-C6-WROOM-1 for the VoiceS3R (2026-12-18, user: BLE to receive a blood pressure monitor and the RS-232 / NFC as B;
no audio, no Wi-Fi in use). The case is concept_d() in station/build_station_print.py; the numbers both use are in
station/print_d_layout.py (case coords = board coords: x left -> right, y front -> back).

  - U6 ESP32-C6-WROOM-1-N8 (LCSC C5366877, JLC Economic), on -x turned 180: its antenna to the
    front wall, nothing (tracks, vias, pour, F and B) under it and out to the front edge (ANT_KEEP). Its USB
    Serial/JTAG is the USB-C (flashing and the log), UART1 (GPIO10 TX / GPIO11 RX) U1 (RS-232), I2C (GPIO4 SDA /
    GPIO5 SCL) the Grove J6 for the Unit NFC. EN: 10 k up, 1 uF down; GPIO8 (a strap) 10 k up; GPIO9 (BOOT) on a
    test pad and (v0.98) the button SW1. Test pads on B (the floor side): BOOT, GND, EN, TX0, RX0.
  - J1 USB-C (HRO TYPE-C-31-M-12) on the back edge, opening +y: 5.1 k on CC1 / CC2 (a sink), U2 USBLC6-2SC6 on D+ / D-,
    U3 ME6211C33 (500 mA: the C6's BLE TX peaks 130..309 mA) 5 V -> 3.3 V. The Grove's 5 V is the USB's.
  - U1 SP3232EEY (MAX3232's pinout, TSSOP-16; LCSC C13482, a JLC Basic part), J4 DB9 male RA on the +x edge (its
    flange on the edge, the shell out through the case's wall), as print_b's circuit but SW1: v0.89 (2026-12-18, user:
    the Extended parts' fees) has it as two 0 ohm resistors R8 / R9 in its 1+2 (passthrough) places (TXO -> DB9 3,
    RXI <- DB9 2); a cross cable for an alcohol checker that needs it. U1 was the MAX3232EIDR (C193666, Extended).
  - J6 Grove HY2.0 (C722729, its own footprint) on the front, opening -y: 1 GND, 2 5V, 3 SDA, 4 SCL (pad 1 takes the
    Grove cable's black wire, as print_b from v0.58).
  - Two M2 holes over the floor's bosses (H1 / H2); notches under the lid's ledges and round the front-+x corner's
    column (the board drops into the case with everything on it).
  - Every part with a pin 1 has a silk dot by it (the user: JLC asked about rotations before).

Routing: `python3 build_board_d.py dsn` -> station_board_print_d.dsn -> freerouting 2.6.0 -> station_board_print_d.ses
(kept in git), then `python3 build_board_d.py` reads it, adds GND stitching and the pours.
"""
import math, os, re, sys
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'station'))
from kicad_ses import import_ses, prune_dangling  # noqa: E402
import print_d_layout as L  # noqa: E402

NAME = 'station_board_print_d'
VER = open(os.path.join(HERE, '..', '..', 'VERSION')).read().strip()
FP = '/usr/share/kicad/footprints/'
OX, OY = 100.0, 100.0
mm = pcbnew.FromMM
DSN = 'dsn' in sys.argv[1:]


def P(x, y):
    return pcbnew.VECTOR2I(mm(OX + x), mm(OY - y))


def xy(v):
    return (round(pcbnew.ToMM(v.x) - OX, 3), round(OY - pcbnew.ToMM(v.y), 3))


# ---- the outline: the rectangle with its corners chamfered, notched under the lid's ledges and round the corner column
def outline(n=12):
    c = L.BOARD_CH
    if not L.BOARD_NOTCHES:
        x0, x1, y0, y1 = L.BX0, L.BX1, L.BY0, L.BY1
        return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c),
                (x0, y0 + c)]
    x0, x1, y0, y1 = L.BX0, L.BX1, L.BY0, L.BY1
    kx, ky = L.CORNER
    r = L.CORNER_NOTCH
    pts = [(x0 + c, y0), (kx - r, y0), (kx - r, ky)]
    for k in range(1, n):                       # the arc round the column, from its -x to its +y
        t = math.radians(180 - 90 * k / n)
        pts.append((kx + r * math.cos(t), ky + r * math.sin(t)))
    pts += [(kx, ky + r), (x1, ky + r)]
    right = sorted(L.ledge_notch(x, y) for x, y in L.LID_LEDGES if x > 0)
    left = sorted((L.ledge_notch(x, y) for x, y in L.LID_LEDGES if x < 0), key=lambda q: -q[2])
    top_r = None
    for nx0, nx1, ny0, ny1 in right:
        pts += [(x1, ny0), (nx0, ny0)]
        if ny1 > y1:
            top_r = nx0
            break
        pts += [(nx0, ny1), (x1, ny1)]
    if top_r is None:
        pts += [(x1, y1 - c), (x1 - c, y1)]
    else:
        pts += [(top_r, y1)]
    top_l = next((nx1 for nx0, nx1, ny0, ny1 in left if ny1 > y1), None)
    if top_l is None:
        pts += [(x0 + c, y1), (x0, y1 - c)]
    else:
        pts += [(top_l, y1)]
    for nx0, nx1, ny0, ny1 in left:
        if ny1 > y1:
            pts += [(nx1, ny0), (x0, ny0)]
        else:
            pts += [(x0, ny1), (nx1, ny1), (nx1, ny0), (x0, ny0)]
    pts += [(x0, y0 + c)]
    return pts


OUTLINE = outline()


def in_poly(pts, x, y):
    c = False
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c


def edge_d(pts, x, y):
    d = 1e9
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        dx, dy = x1 - x0, y1 - y0
        t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)))
        d = min(d, math.hypot(x - x0 - t * dx, y - y0 - t * dy))
    return d


def inside(x, y, m=0.0):
    return in_poly(OUTLINE, x, y) and edge_d(OUTLINE, x, y) >= m


def hole_d(x, y):
    return min(math.hypot(x - hx, y - hy) for hx, hy in L.HOLES)


b = pcbnew.BOARD()
ds = b.GetDesignSettings()
ds.SetCopperLayerCount(2)
ds.SetBoardThickness(mm(1.6))
nc = ds.m_NetSettings.m_DefaultNetClass
nc.SetClearance(mm(0.15)); nc.SetTrackWidth(mm(0.25))
nc.SetViaDiameter(mm(0.6)); nc.SetViaDrill(mm(0.3))

nets = {}
for n in ['GND', '5V', '3V3', 'CC1', 'CC2', 'UDP', 'UDN', 'EN', 'IO8', 'BOOT', 'TXD0', 'RXD0', 'TX1', 'RX1', 'SDA', 'SCL',
          'C1P', 'C1N', 'C2P', 'C2N', 'VP', 'VN', 'D2', 'D3', 'C6P', 'C6N', 'J5P', 'J5N', 'CC5A', 'CC5B', 'XI', 'XO',
          'HUB33']:
    ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); nets[n] = ni

LIBS = {}
LOCAL = os.path.join(HERE, '..', 'vein_base.pretty')


def load(lib, name, ref, value, x, y, rot=0):
    path = LOCAL if lib == 'vein_base.pretty' else FP + lib
    fp = pcbnew.FootprintLoad(path, name)
    nick = lib.removesuffix('.pretty')
    LIBS[nick] = '${KIPRJMOD}/../vein_base.pretty' if lib == 'vein_base.pretty' else FP + lib
    fp.SetFPID(pcbnew.LIB_ID(nick, name))
    fp.SetReference(ref); fp.SetValue(value)
    b.Add(fp)
    fp.SetPosition(P(x, y))
    fp.SetOrientationDegrees(rot)
    return fp


def wire(fp, table):
    for p in fp.Pads():
        n = table.get(p.GetNumber())
        if n:
            p.SetNet(nets[n])


def two(lib, name, ref, value, a, c, x, y, rot=0):
    fp = load(lib, name, ref, value, x, y, rot)
    wire(fp, {'1': a, '2': c})
    return fp


def R(ref, value, a, c, x, y, rot=0):
    return two('Resistor_SMD.pretty', 'R_0603_1608Metric', ref, value, a, c, x, y, rot)


def C(ref, value, a, c, x, y, rot=0):
    return two('Capacitor_SMD.pretty', 'C_0603_1608Metric', ref, value, a, c, x, y, rot)


def via(net, x, y, locked=False):
    v = pcbnew.PCB_VIA(b); v.SetPosition(P(x, y)); v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3))
    v.SetNet(nets[net]); v.SetLocked(locked); b.Add(v)


# ======== U6 ESP32-C6-WROOM-1-N8 (datasheet v1.4 table 3-1), turned 180: the antenna to the front ========
U6 = load('vein_base.pretty', 'ESP32-C6-WROOM-1', 'U6', 'ESP32-C6-WROOM-1-N8', L.UX, L.UY, 180)
wire(U6, {'1': 'GND', '28': 'GND', '29': 'GND', '2': '3V3', '3': 'EN', '10': 'IO8', '15': 'BOOT',
          '13': 'C6N', '14': 'C6P', '11': 'TX1', '12': 'RX1', '4': 'SDA', '5': 'SCL', '24': 'RXD0', '25': 'TXD0'})
ANT_KEEP = (L.C6_X0 - 1.0, L.C6_X0 + L.C6_W + 1.0, L.YI0 - 1.0, L.C6_Y0 + L.C6_ANT)   # x0, x1, y0, y1
if DSN:                                             # the exposed pad (29) to the B.Cu pour: a via at its middle
    ep = [xy(p.GetPosition()) for p in U6.Pads() if p.GetNumber() == '29']
    via('GND', sum(q[0] for q in ep) / len(ep), sum(q[1] for q in ep) / len(ep))
# the column between the C6 and the DB9 (x 2.45..4.16, behind J6): its 3V3 / EN / GPIO8 parts and the I2C pull-ups
SX = 3.305
C('C11', '100nF', '3V3', 'GND', SX, 15.6, 90)            # at the 3V3 pin (2)
C('C10', '10uF', '3V3', 'GND', SX, 18.6, 90)
C('C12', '1uF', 'EN', 'GND', SX, 21.6, 90)               # EN's RC (datasheet: 10 k, 1 uF)
R('R6', '10k', '3V3', 'EN', SX, 24.6, 90)
R('R7', '10k', '3V3', 'IO8', SX, 27.6, 90)               # GPIO8 high (the download boot needs it so)
R('R1', '4.7k', '3V3', 'SDA', SX, 30.6, 90)              # I2C pull-ups for J6
R('R2', '4.7k', '3V3', 'SCL', SX, 33.6, 90)
# the factory's pads on B under the C6 (clear of its antenna)
TP = [('TP1', 'BOOT'), ('TP2', 'GND'), ('TP3', 'EN'), ('TP4', 'TXD0'), ('TP5', 'RXD0')]
TPX, TPY, TPP = -14.0, 20.0, 2.6
for i, (ref, n) in enumerate(TP):
    t = load('TestPoint.pretty', 'TestPoint_Pad_D1.5mm', ref, n, TPX + TPP * i, TPY)
    t.Flip(t.GetPosition(), False)
    wire(t, {'1': n})
    t.SetAttributes(t.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_EXCLUDE_FROM_BOM)
    t.Reference().SetVisible(False)

# ======== SW1 BOOT (v0.98): GPIO9 to GND while the USB goes in = the ROM's download mode ========
# (a C6 fresh from the reel has no app and keeps resetting its USB: the browser lost it; the test pads TP1 / TP2 stay)
SW1 = load('vein_base.pretty', 'SW_Push_XUNPU_TS-1088', 'SW1', 'BOOT', *L.BOOT_XY, 90)
_sp = sorted(SW1.Pads(), key=lambda p: xy(p.GetPosition())[1])        # (the front one beside U6's pin 15)
_sp[0].SetNet(nets['BOOT']); _sp[1].SetNet(nets['GND'])
SW1.Reference().SetVisible(False)
_u15 = next(xy(p.GetPosition()) for p in U6.Pads() if p.GetNumber() == '15')
_s0 = xy(_sp[0].GetPosition())
for q0, q1 in ((_u15, (_u15[0], _s0[1] - 1.6)), ((_u15[0], _s0[1] - 1.6), (_s0[0], _s0[1] - 1.6 + _s0[0] - _u15[0])),
               ((_s0[0], _s0[1] - 1.6 + _s0[0] - _u15[0]), _s0)):
    t = pcbnew.PCB_TRACK(b); t.SetStart(P(*q0)); t.SetEnd(P(*q1)); t.SetWidth(mm(0.2)); t.SetLayer(pcbnew.F_Cu)
    t.SetNet(nets['BOOT']); t.SetLocked(True); b.Add(t)

# ======== J6 Grove (HY2.0, its own footprint as print_b), opening -y ========
J6 = load('vein_base.pretty', 'HY2.0_CAX_HY2.0-4P-WT_1x04-1MP_P2.00mm_Horizontal', 'J6',
          'Grove HY2.0-4P RA (NFC: SDA GPIO4, SCL GPIO5)', L.GX, L.GY, 0)
wire(J6, {'1': 'GND', '2': '5V', '3': 'SDA', '4': 'SCL', 'MP': 'GND'})
J6.Reference().SetVisible(False)                   # (it fell on the DB9's fixing hole's ring; B's silk names J6)

# ======== U1 SP3232E (MAX3232's pinout, TSSOP-16) + its caps, behind the C6 ========
U1 = load('Package_SO.pretty', 'TSSOP-16_4.4x5mm_P0.65mm', 'U1', 'SP3232EEY', *L.U1_XY, 0)
wire(U1, {'1': 'C1P', '2': 'VP', '3': 'C1N', '4': 'C2P', '5': 'C2N', '6': 'VN', '10': 'GND',
          '11': 'TX1', '12': 'RX1', '13': 'D2', '14': 'D3', '15': 'GND', '16': '3V3'})   # (v0.95: to the DB9 straight)
for i, (ref, a, c) in enumerate([('C1', 'C1P', 'C1N'), ('C2', 'C2P', 'C2N'), ('C3', 'VP', 'GND'), ('C4', 'VN', 'GND')]):
    C(ref, '100nF', a, c, -11.2 + 1.9 * i, 39.3, 90)
C('C5', '100nF', '3V3', 'GND', -3.2, 38.6, 90)

# ======== U4 CH334F USB 2.0 hub (v0.95, user: a camera on the USB too): up from J1, port 1 the C6, port 2 J5 ========
# (as fp008_board's: self-powered from 5V, its LDO's 3.3 V on VDD33 = HUB33, a 12 MHz crystal with no load caps)
U4 = load('Package_DFN_QFN.pretty', 'QFN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm', 'U4', 'CH334F', *L.U4_XY, L.U4_ROT)
wire(U4, {'25': 'GND', '3': 'XO', '4': 'XI', '7': 'C6N', '8': 'C6P', '9': 'J5N', '10': 'J5P',
          '14': 'UDN', '15': 'UDP', '19': '5V', '20': 'HUB33'})
if DSN:                                             # its exposed pad (its only GND) to the B.Cu pour
    hx_, hy_ = L.U4_XY
    for dx in (-0.7, 0.7):
        for dy in (-0.7, 0.7):
            via('GND', hx_ + dx, hy_ + dy)
Y1 = load('Crystal.pretty', 'Crystal_SMD_3225-4Pin_3.2x2.5mm', 'Y1', '12MHz', *L.Y1_XY, 0)
wire(Y1, {'1': 'XO', '3': 'XI', '2': 'GND', '4': 'GND'})
C('C13', '1uF', '5V', 'GND', -4.3, 36.3, 180)       # V5
C('C14', '10uF', 'HUB33', 'GND', -4.5, 29.75, 270)   # VDD33
C('C15', '100nF', 'HUB33', 'GND', -4.5, 32.9, 270)

# ======== J4 DB9 male RA on the +x edge (passthrough: U1's T1OUT to its 3, R1IN from its 2) ========
J4 = load('Connector_Dsub.pretty', 'DSUB-9_Male_Horizontal_P2.77x2.84mm_EdgePinOffset7.70mm_Housed_MountingHolesOffset9.12mm',
          'J4', 'DB9 male RA (to the alcohol checker)', 0, 0, 90)
DB9_PIN_FACE = 10.94                                # pin 1's row to the flange's face (the footprint's F.Fab; print_b)
p1 = next(p for p in J4.Pads() if p.GetNumber() == '1')
px, py = xy(p1.GetPosition())
J4.Move(pcbnew.VECTOR2I(mm((L.BX1 - DB9_PIN_FACE) - px), -mm((L.DY - 5.54) - py)))
wire(J4, {'2': 'D2', '3': 'D3', '5': 'GND', '0': 'GND'})
# v0.90 (user): the DB9 is soldered by hand (JLC's), so other nets keep J4_CLR off its pads, not the 0.15 rule: its
# pads go into the DSN J4_CLR - 0.15 fatter all round (the DSN carries no per-pad clearance), checked after the import
J4_CLR = 0.3
if DSN:
    for p_ in J4.Pads():
        g_ = mm(2 * (J4_CLR - 0.15))
        p_.SetSize(pcbnew.VECTOR2I(p_.GetSize().x + g_, p_.GetSize().y + g_))

# ======== J1 USB-C (power and data) on the back edge, U2 ESD, U3 LDO ========
USB_GND = {'A1': 'GND', 'A12': 'GND', 'B1': 'GND', 'B12': 'GND', 'S1': 'GND'}
J1 = load('Connector_USB.pretty', 'USB_C_Receptacle_HRO_TYPE-C-31-M-12', 'J1', 'USB-C', L.USB_X, L.USB_Y, 180)
wire(J1, {**USB_GND, 'A5': 'CC1', 'B5': 'CC2', 'A4': '5V', 'A9': '5V', 'B4': '5V', 'B9': '5V',
          'A6': 'UDP', 'B6': 'UDP', 'A7': 'UDN', 'B7': 'UDN'})
R('R3', '5.1k', 'CC1', 'GND', -11.8, 44.7, 90)
R('R4', '5.1k', 'CC2', 'GND', -4.6, 42.8, 90)
U2 = load('Package_TO_SOT_SMD.pretty', 'SOT-23-6', 'U2', 'USBLC6-2SC6', L.USB_X, 43.6, 90)
wire(U2, {'1': 'UDP', '6': 'UDP', '3': 'UDN', '4': 'UDN', '2': 'GND', '5': '5V'})
U3 = load('Package_TO_SOT_SMD.pretty', 'SOT-23-5', 'U3', 'ME6211C33M5G-N', *L.U3_XY, 0)   # (v0.99: between the two USB-Cs)
wire(U3, {'1': '5V', '2': 'GND', '3': '5V', '5': '3V3'})
C('C7', '10uF', '5V', 'GND', L.U3_XY[0], L.U3_XY[1] - 3.6, 0)   # 5 V in (and the USB's bulk)
C('C8', '1uF', '3V3', 'GND', L.U3_XY[0], L.U3_XY[1] - 5.5, 0)   # 3.3 V out
# ======== J5 USB-C: the hub's port 2 for a camera (v0.95), right of J1 on the back edge; 5 V straight from J1 ========
J5 = load('Connector_USB.pretty', 'USB_C_Receptacle_HRO_TYPE-C-31-M-12', 'J5', 'USB-C (camera)', L.J5_X, L.USB_Y, 180)
wire(J5, {**USB_GND, 'A5': 'CC5A', 'B5': 'CC5B', 'A4': '5V', 'A9': '5V', 'B4': '5V', 'B9': '5V',
          'A6': 'J5P', 'B6': 'J5P', 'A7': 'J5N', 'B7': 'J5N'})
R('R10', '56k', '5V', 'CC5A', -1.0, 44.4, 0)      # CC1 / CC2 Rp to 5V (a source: default USB power)
R('R11', '56k', '5V', 'CC5B', 2.0, 44.4, 0)   # (in front of J5, between H2 and the DB9)
# each USB-C's two 5V pad pairs (A4 / B9, A9 / B4) tied by a via beside each and B.Cu between them (as fp008_board),
# locked: fixed wiring in the DSN, drawn here in both runs
for j_ in (J1, J5):
    (xa, ya), (xb, yb) = (xy(q.GetPosition()) for q in j_.Pads() if q.GetNumber() in ('A4', 'A9'))
    yv = ya - 1.18
    for (x0, y0), (x1, y1), lay in (((xa, ya), (xa, yv), pcbnew.F_Cu), ((xb, yb), (xb, yv), pcbnew.F_Cu),
                                    ((xa, yv), (xb, yv), pcbnew.B_Cu)):
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(x0, y0)); t.SetEnd(P(x1, y1)); t.SetWidth(mm(0.5))
        t.SetLayer(lay); t.SetNet(nets['5V']); t.SetLocked(True); b.Add(t)
    for xv in (xa, xb):
        via('5V', xv, yv, locked=True)

# ======== v0.99: the 480 Mbps pairs (J1 - U2 - U4, U4 - J5) and U4's crystal, by hand and locked ========
# F.Cu alone, no vias, 0.25 wide 0.15 apart (the pads' spreads apart), over the B.Cu pour. freerouting had split the
# upstream pair over both layers (27.1 / 30.6 long, 3 / 2 vias) and led XO 20 round the chip through B.Cu
UX_, JX_ = L.USB_X, L.J5_X                    # J1's / J5's middles
PY = [xy(p_.GetPosition())[1] for p_ in J1.Pads() if p_.GetNumber() == 'A6'][0]      # the USB-Cs' pad row
PAIRS = {
    'UDP': [[(UX_ + 0.25, PY), (UX_ + 0.25, PY + 1.005), (UX_ - 0.75, PY + 1.005), (UX_ - 0.75, PY)],
            [(UX_ - 0.75, PY), (UX_ - 0.75, 45.5), (UX_ - 0.95, 45.3), (UX_ - 0.95, 41.95), (UX_ + 0.1, 40.9),
             (-2.77, 40.9), (-1.7, 39.83), (-1.7, 36.45), (-0.85, 35.6), (-0.85, 34.863)]],
    'UDN': [[(UX_ - 0.25, PY), (UX_ - 0.25, PY - 1.005), (UX_ + 0.75, PY - 1.005)],
            [(UX_ + 0.75, PY), (UX_ + 0.75, PY - 1.005), (UX_ + 0.75, 45.5), (UX_ + 0.95, 45.3), (UX_ + 0.95, 41.4),
             (UX_ + 1.05, 41.3), (-2.6, 41.3), (-1.295, 39.995), (-1.295, 36.62), (-0.35, 35.675), (-0.35, 34.863)]],
    # (J5's between the DB9's end and J5's 5V tie via)
    'J5P': [[(0.862, 33.15), (1.4, 33.15), (1.65, 33.4), (1.65, 36.6), (3.55, 38.5), (3.55, 45.35), (4.25, 46.05),
             (JX_ - 1.15, 46.05), (JX_ - 0.75, 46.45), (JX_ - 0.75, PY)],
            [(JX_ - 0.75, PY), (JX_ - 0.75, PY + 1.005), (JX_ + 0.25, PY + 1.005), (JX_ + 0.25, PY)]],
    'J5N': [[(0.862, 32.65), (1.8, 32.65), (2.05, 32.9), (2.05, 36.43), (3.95, 38.33), (3.95, 45.18), (4.42, 45.65),
             (JX_ - 0.98, 45.65), (JX_ - 0.25, 46.38), (JX_ - 0.25, PY)],
            [(JX_ - 0.25, PY - 1.005), (JX_ + 0.75, PY - 1.005), (JX_ + 0.75, PY)]],
    'XO': [[(-1.35, 30.938), (-1.35, 30.2), (-1.1, 29.95), (-1.1, 28.2), (-1.9, 27.4), (-2.2, 27.4)]],
    # (V5's and VDD33's necks to their caps: freerouting's 0.5 wide 5V came 0.125 from the next pin)
    '5V': [[(-3.062, 34.15), (-3.525, 34.613), (-3.525, 36.3)]], 'HUB33': [[(-3.062, 33.65), (-4.5, 33.65)]],
    'XI': [[(-0.85, 30.938), (-0.85, 30.5), (-0.5, 30.15), (-0.5, 29.6), (0.0, 29.1)]],
}
for n_, paths in PAIRS.items():
    for pts in paths:
        for q0, q1 in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b); t.SetStart(P(*q0)); t.SetEnd(P(*q1)); t.SetWidth(mm(0.25))
            t.SetLayer(pcbnew.F_Cu); t.SetNet(nets[n_]); t.SetLocked(True); b.Add(t)
# each pair's two main paths within 1.27 mm (50 mil: TI SPRAAR7's skew within a USB 2.0 pair)
LEN = {n_: max(sum(math.dist(q0, q1) for q0, q1 in zip(p_, p_[1:])) for p_ in paths) for n_, paths in PAIRS.items()}
print('pairs', {n_: round(v_, 2) for n_, v_ in LEN.items()})
for p_, n_ in (('UDP', 'UDN'), ('J5P', 'J5N')):
    assert abs(LEN[p_] - LEN[n_]) <= 1.27, (p_, n_, LEN[p_], LEN[n_])

# ======== H1 / H2: M2 self-tapping screws into the floor's bosses ========
HOLE_D = 2.5          # v0.94 (user): the case E's M2 x 10 (JLCMC ST2) self-tapping screws pass through (2.2 may bite)
for i, (x, y) in enumerate(L.HOLES, 1):
    h = load('MountingHole.pretty', 'MountingHole_2.2mm_M2', f'H{i}', 'M2', x, y)
    for p_ in h.Pads():                         # NPTH: the hole is the pad
        p_.SetDrillSize(pcbnew.VECTOR2I(mm(HOLE_D), mm(HOLE_D))); p_.SetSize(pcbnew.VECTOR2I(mm(HOLE_D), mm(HOLE_D)))


def box(bb_):
    return (pcbnew.ToMM(bb_.GetLeft()) - OX, OY - pcbnew.ToMM(bb_.GetBottom()),
            pcbnew.ToMM(bb_.GetRight()) - OX, OY - pcbnew.ToMM(bb_.GetTop()))


for (a, c), (d, e) in zip(OUTLINE, OUTLINE[1:] + OUTLINE[:1]):
    sh = pcbnew.PCB_SHAPE(b); sh.SetShape(pcbnew.SHAPE_T_SEGMENT)
    sh.SetStart(P(a, c)); sh.SetEnd(P(d, e)); sh.SetLayer(pcbnew.Edge_Cuts); sh.SetWidth(mm(0.1)); b.Add(sh)

# ---- checks: every courtyard inside the outline (J1's front and J4's shell out past the edges, as they must be), every
# pad 0.5 inside it, the parts clear of the screws' heads and the antenna's area
for fp in b.GetFootprints():
    ref = fp.GetReference()
    cy_ = fp.GetCourtyard(pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd)
    if cy_.OutlineCount() and not ref.startswith('H'):
        x0_, y0_, x1_, y1_ = box(cy_.BBox())
        if ref in ('J1', 'J5'):
            y1_ = min(y1_, L.BY1 - 0.01)
        if ref == 'U6':                             # its courtyard's front corners reach into the board's chamfers
            x0_, y0_, x1_, y1_ = L.C6_X0, L.C6_Y0, L.C6_X0 + L.C6_W, L.C6_Y0 + L.C6_L   # (the module; its pads below)
        if ref == 'J6':                             # its courtyard's front-+x corner reaches into the column's notch
            x0_, y0_, x1_, y1_ = L.GX - 6.0, L.GF, L.GX + 6.0, L.GY + 5.85   # (its body, its pads' back)
        if ref == 'J4':                             # its courtyard runs 0.5 past the flange's ends, by the back-+x
            x1_ = min(x1_, L.BX1 - 0.01)            # ledge's notch: its pads are checked below
            y0_, y1_ = L.DY - L.DB9_HALF_W, L.DY + L.DB9_HALF_W
        for qx in (x0_, x1_):
            for qy in (y0_, y1_):
                assert inside(qx, qy), (ref, 'courtyard off the board', round(qx, 2), round(qy, 2))
        if not fp.IsFlipped():
            for hx, hy in L.HOLES:                  # the screws' heads (M2 pan / self-tapping, 3.8): 2.4 off
                assert math.hypot(max(x0_ - hx, 0, hx - x1_), max(y0_ - hy, 0, hy - y1_)) >= 2.4, (ref, 'by a screw hole')
    if ref.startswith('H'):
        continue
    for p in fp.Pads():
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            continue
        x0_, y0_, x1_, y1_ = box(p.GetBoundingBox())
        for qx in (x0_, x1_):
            for qy in (y0_, y1_):
                if ref == 'J4' and qx > L.BX1 - 0.5:
                    continue
                assert inside(qx, qy, 0.5), (ref, p.GetNumber(), 'pad by the edge', round(qx, 2), round(qy, 2))
        if p.GetNetname() and ref != 'U6':          # only U6's own pads in the antenna's area (J6's MP are outside)
            assert x0_ >= ANT_KEEP[1] or y0_ >= ANT_KEEP[3], (ref, p.GetNumber(), 'in the antenna\'s area')
for j_ in (J1, J5):
    x0_, y0_, x1_, y1_ = box(j_.GetCourtyard(pcbnew.F_CrtYd).BBox())
    assert y1_ > L.BY1, (j_.GetReference(), 'not at the back edge')
fab = [box(s.GetBoundingBox()) for s in J1.GraphicalItems() if s.GetLayer() == pcbnew.F_Fab and s.GetClass() == 'MGRAPHIC']
front = max(q[3] for q in fab)
assert abs(front - 0.05 - L.USB_FRONT) < 0.02, ('J1 front', front, L.USB_FRONT)   # (the F.Fab line's half width)


def text(s, x, y, layer=pcbnew.B_SilkS, size=0.8, rot=0):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(P(x, y)); t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(0.15)); t.SetTextAngleDegrees(rot)
    if layer == pcbnew.B_SilkS:
        t.SetMirrored(True)
    b.Add(t)
    assert inside(x - len(s) * 0.4 * size, y, 0.3) and inside(x + len(s) * 0.4 * size, y, 0.3), s


# the outside of the board is B (the floor side): labels there (read with the board out of the case)
for i, (ref, n) in enumerate(TP):
    text(['BOOT', 'GND', 'EN', 'TX0', 'RX0'][i], TPX + TPP * i, TPY + 1.6)
text(f'STATION D v{VER}', -7.5, 15.0)
text('RS232 PASSTHROUGH', -5.0, 44.5)
text('PC', L.USB_X, 49.0)
text('CAMERA', L.J5_X, 49.0)
text('J6 1:G 2:5V 3:SDA 4:SCL', 4.5, 10.0 + 6.0)
text('BOOT', L.BOOT_XY[0], L.BOOT_XY[1] + 3.8, layer=pcbnew.F_SilkS)     # (on F: the button's)

# a pin-1 dot on F.SilkS by every part with a pin 1 (U6's is in its footprint): beside pad 1, outward from the
# part's middle, the first spot 0.15 off every F pad and out of every other part's courtyard (as fp008_board f16)
PIN1 = ['U1', 'U2', 'U3', 'U4', 'Y1', 'J6', 'J4']
PIN1_R, PIN1_CLR = 0.2, 0.15
crt_ = {f.GetReference(): f.GetCourtyard(pcbnew.F_CrtYd) for f in b.GetFootprints() if not f.IsFlipped()}
for ref_ in PIN1:
    fp_ = next(f for f in b.GetFootprints() if f.GetReference() == ref_)
    p1 = next(p for p in fp_.Pads() if p.GetNumber() == '1')
    px_, py_ = xy(p1.GetPosition())
    mx_, my_ = xy(fp_.GetPosition())
    a0 = math.atan2(py_ - my_, px_ - mx_)
    spot = None
    for d_ in (0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.9, 2.2):
        for da in (0, 30, -30, 60, -60, 90, -90, 120, -120):
            t_ = a0 + math.radians(da)
            cx_, cy_ = px_ + d_ * math.cos(t_), py_ + d_ * math.sin(t_)
            if not inside(cx_, cy_, 0.3):
                continue
            if any(r_ != ref_ and c_.OutlineCount() and c_.Collide(P(cx_, cy_), mm(PIN1_R)) for r_, c_ in crt_.items()):
                continue
            if all(math.hypot(max(x0 - cx_, 0, cx_ - x1), max(y0 - cy_, 0, cy_ - y1)) >= PIN1_R + PIN1_CLR
                   for f in b.GetFootprints() if not f.IsFlipped() for p in f.Pads()
                   for x0, y0, x1, y1 in [box(p.GetBoundingBox())]):
                spot = (cx_, cy_)
                break
        if spot:
            break
    assert spot, (ref_, 'no room for the pin-1 dot')
    cx_, cy_ = spot
    g = pcbnew.FP_SHAPE(fp_); g.SetShape(pcbnew.SHAPE_T_CIRCLE); g.SetFilled(True); g.SetLayer(pcbnew.F_SilkS)
    g.SetWidth(mm(0.1)); g.SetStart(P(cx_, cy_)); g.SetEnd(P(cx_ + PIN1_R - 0.05, cy_)); g.SetLocalCoord(); fp_.Add(g)


def rule_area(pts, layers, pour=False):
    """No tracks, vias or pour (pour: the pour and vias may stay, only tracks are kept out)."""
    for lay in layers:
        k = pcbnew.ZONE(b); k.SetIsRuleArea(True); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(not pour)
        k.SetDoNotAllowCopperPour(not pour); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
        k.SetLayer(lay); ko = k.Outline(); ko.NewOutline()
        for x_, y_ in pts:
            q_ = P(x_, y_); ko.Append(q_.x, q_.y)
        b.Add(k)


# the C6's antenna: no tracks, vias or pour under it and out to the front edge, F and B
a0x, a1x, a0y, a1y = ANT_KEEP
rule_area([(a0x, a0y), (a1x, a0y), (a1x, a1y), (a0x, a1y)], (pcbnew.F_Cu, pcbnew.B_Cu))
# v0.99: B.Cu under the crystal and the pairs' long runs: the GND pour alone (freerouting took the RS-232's D2 under
# the crystal)
for x0_, x1_, y0_, y1_ in ((-3.3, 1.1, 26.6, 31.4), (-2.3, 0.0, 34.0, 41.0), (1.35, 2.35, 32.4, 36.4)):
    rule_area([(x0_, y0_), (x1_, y0_), (x1_, y1_), (x0_, y1_)], (pcbnew.B_Cu,), pour=True)
# the notches' inner edges: freerouting keeps its clearance off the outer outline only (a track ran 0.26 off the
# back-left ledge's notch), so no tracks / vias within 0.55 of them
for x, y in (L.LID_LEDGES if L.BOARD_NOTCHES else []):
    nx0, nx1, ny0, ny1 = L.ledge_notch(x, y)
    rule_area([(nx0 - 0.55, ny0 - 0.55), (nx1 + 0.55, ny0 - 0.55), (nx1 + 0.55, ny1 + 0.55), (nx0 - 0.55, ny1 + 0.55)],
              (pcbnew.F_Cu, pcbnew.B_Cu))
kr = L.CORNER_NOTCH + 0.55
if L.BOARD_NOTCHES:
    rule_area([(L.CORNER[0] + kr * math.cos(math.radians(a_)), L.CORNER[1] + kr * math.sin(math.radians(a_)))
           for a_ in range(0, 360, 15)], (pcbnew.F_Cu, pcbnew.B_Cu))


def stitch(b, pitch=2.5, clr=0.25):
    """GND vias on a grid wherever nothing else is: they tie the F.Cu pour pieces between the tracks to B.Cu."""
    r = 0.3 + clr
    items = [t.GetEffectiveShape() for t in b.GetTracks()]
    items += [p.GetEffectiveShape() for fp in b.GetFootprints() for p in fp.Pads()]
    crt = [fp.GetCourtyard(pcbnew.F_CrtYd) for fp in b.GetFootprints()]
    n = 0
    y = L.BY0 + 1.5
    while y < L.BY1 - 1.0:
        x = L.BX0 + 1.5
        while x < L.BX1 - 1.0:
            q = P(x, y)
            ok = (inside(x, y, 1.0) and hole_d(x, y) > 2.4
                  and not (ANT_KEEP[0] - 0.5 < x < ANT_KEEP[1] + 0.5 and y < ANT_KEEP[3] + 0.5)
                  and not any(c.OutlineCount() and c.Contains(q) for c in crt)
                  and not any(s.Collide(q, mm(r)) for s in items))
            if ok:
                v = pcbnew.PCB_VIA(b); v.SetPosition(q); v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3))
                v.SetNet(nets['GND']); b.Add(v); items.append(v.GetEffectiveShape()); n += 1
            x += pitch
        y += pitch
    print(f'stitching vias: {n}')


def tie_islands(b, r=0.35, step=0.2):
    """A GND via into each filled pour piece (either layer) that has none, where both layers' fill has room for it,
    preferring spots outside the courtyards (as fp008_board). Returns the number of vias added."""
    fills = {z.GetLayer(): z.GetFilledPolysList(z.GetLayer()) for z in b.Zones()
             if not z.GetIsRuleArea() and z.GetNetname() == 'GND'}
    gvias = [v.GetPosition() for v in b.GetTracks() if v.GetClass() == 'PCB_VIA' and v.GetNetname() == 'GND']
    crt = [fp.GetCourtyard(pcbnew.F_CrtYd) for fp in b.GetFootprints()]
    ring = [(mm(r * math.cos(a)), mm(r * math.sin(a))) for a in [k * math.pi / 4 for k in range(8)]]
    pth = [p.GetPosition() for f in b.GetFootprints() for p in f.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH]

    def room(poly, q):
        return poly.Contains(q) and all(poly.Contains(pcbnew.VECTOR2I(q.x + dx, q.y + dy)) for dx, dy in ring)

    added = 0
    for lay, fill in fills.items():
        other = [f for l_, f in fills.items() if l_ != lay][0]
        for i in range(fill.OutlineCount()):
            piece = pcbnew.SHAPE_POLY_SET(); piece.AddOutline(fill.Outline(i))
            for h in range(fill.HoleCount(i)):
                piece.AddHole(fill.Hole(i, h))
            if any(piece.Contains(g) for g in gvias):
                continue
            bb = fill.Outline(i).BBox()
            best = None
            y = bb.GetTop()
            while y <= bb.GetBottom() and best is None:
                x = bb.GetLeft()
                while x <= bb.GetRight():
                    q = pcbnew.VECTOR2I(x, y)
                    if (room(piece, q) and room(other, q) and hole_d(*xy(q)) > 2.4
                            and not any((q - h).EuclideanNorm() < mm(0.9) for h in pth)):
                        if not any(c.OutlineCount() and c.Contains(q) for c in crt):
                            best = q
                            break
                        best = best or q
                    x += mm(step)
                y += mm(step)
            if best is not None:
                v = pcbnew.PCB_VIA(b); v.SetPosition(best); v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3))
                v.SetNet(b.FindNet('GND')); b.Add(v); gvias.append(best); added += 1
            else:
                print('no room for a via in the', pcbnew.LayerName(lay), 'piece at', xy(bb.Centre()))
    print(f'island vias: {added}')
    return added


os.chdir(HERE)
if DSN:
    b.Save(f'{NAME}.kicad_pcb')
    b = pcbnew.LoadBoard(f'{NAME}.kicad_pcb')       # (from a saved board the locked tracks go into the DSN)
    print('dsn', pcbnew.ExportSpecctraDSN(b, f'{NAME}.dsn'))
    # 5V 0.5 wide, 3V3 0.4 (the C6's BLE peaks): net classes written into the DSN for freerouting
    d = open(f'{NAME}.dsn').read()
    i = d.index('    (class kicad_default'); j = d.index('(circuit', i)
    body = d[i:j]
    for n in ('5V', '3V3'):
        body = re.sub(rf'(?<=\s){n}(?=\s)', '', body)
    d = (d[:i] + '    (class PWR 5V\n      (circuit (use_via Via[0-1]_600:300_um))\n'
         '      (rule (width 500) (clearance 150))\n    )\n'
         '    (class P3V3 3V3\n      (circuit (use_via Via[0-1]_600:300_um))\n'
         '      (rule (width 400) (clearance 150))\n    )\n' + body + d[j:])
    open(f'{NAME}.dsn', 'w').write(d)
else:
    if os.path.exists(f'{NAME}.ses'):
        import_ses(b, nets, f'{NAME}.ses', tee=True)
        print('pruned dangling', prune_dangling(b, [t for t in b.GetTracks() if t.GetClass() != 'PCB_VIA' and not t.IsLocked()], True))
        # a T joint (a wire's end on another track's middle: freerouting 2.6.0 onto the USB-C's locked 5V tie) is a
        # dangling end to KiCad's DRC: split the other track there
        split = 0
        for t in [t for t in b.GetTracks() if t.GetClass() != 'PCB_VIA']:
            for o in [o for o in b.GetTracks() if o.GetClass() != 'PCB_VIA']:
                if o.GetNetCode() != t.GetNetCode() or o.GetLayer() != t.GetLayer() or o.m_Uuid.AsString() == t.m_Uuid.AsString():
                    continue
                for p_ in (t.GetStart(), t.GetEnd()):
                    a_, c_ = o.GetStart(), o.GetEnd()
                    if min((p_ - a_).EuclideanNorm(), (p_ - c_).EuclideanNorm()) > 1000 and o.HitTest(p_, 0) and \
                            abs((c_.x - a_.x) * (p_.y - a_.y) - (c_.y - a_.y) * (p_.x - a_.x)) <= 1000 * max(1, (c_ - a_).EuclideanNorm()):
                        n_ = pcbnew.PCB_TRACK(b); n_.SetStart(p_); n_.SetEnd(c_); n_.SetWidth(o.GetWidth())
                        n_.SetLayer(o.GetLayer()); n_.SetNet(o.GetNet()); n_.SetLocked(o.IsLocked()); b.Add(n_)
                        o.SetEnd(p_); split += 1
        print('T joints split', split)
        lone = []                                   # vias joining tracks on one layer only (DRC via_dangling)
        for v in [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA']:
            q = v.GetPosition()
            on = {lay for lay in (pcbnew.F_Cu, pcbnew.B_Cu)
                  if any(o.GetNetCode() == v.GetNetCode() and o.IsOnLayer(lay) and o.HitTest(q) for o in b.GetPads())
                  or any(t.GetClass() != 'PCB_VIA' and t.GetNetCode() == v.GetNetCode() and t.GetLayer() == lay
                         and t.HitTest(q) for t in b.GetTracks())}   # (a track may pass over it, not end there)
            if len(on) == 1 and v.GetNetname() != 'GND':
                lone.append(v)
        for v in lone:
            b.Remove(v)
        print('one-layer vias dropped', len(lone))
        j4 = next(f for f in b.GetFootprints() if f.GetReference() == 'J4')
        for p_ in j4.Pads():                        # (round pads: the distance from the centre less the radius)
            cx_, cy_ = xy(p_.GetPosition())
            r_ = pcbnew.ToMM(p_.GetSize().x) / 2
            for t in b.GetTracks():
                if t.GetNetCode() == p_.GetNetCode() and p_.GetNetCode() > 0:
                    continue
                (ax_, ay_), (bx_, by_) = xy(t.GetStart()), xy(t.GetEnd())
                dx_, dy_ = bx_ - ax_, by_ - ay_
                u_ = max(0.0, min(1.0, ((cx_ - ax_) * dx_ + (cy_ - ay_) * dy_) / (dx_ * dx_ + dy_ * dy_ or 1)))
                d_ = math.hypot(ax_ + u_ * dx_ - cx_, ay_ + u_ * dy_ - cy_) - r_ - pcbnew.ToMM(t.GetWidth()) / 2
                assert d_ >= J4_CLR - 0.01, ('J4', p_.GetNumber(), t.GetNetname(), round(d_, 3))
    stitch(b)
    b.Save(f'{NAME}.kicad_pcb')
    b = pcbnew.LoadBoard(f'{NAME}.kicad_pcb')
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(b.FindNet('GND'))
        ol = z.Outline(); ol.NewOutline()
        for x, y in OUTLINE:
            ol.Append(mm(OX + x), mm(OY - y))
        z.SetLocalClearance(mm(0.25)); z.SetMinThickness(mm(0.25)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)
        b.Add(z)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    for _ in range(3):
        if not tie_islands(b):
            break
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    for z in b.Zones():
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    fills = [z.GetFilledPolysList(z.GetLayer()) for z in b.Zones() if z.GetNetname() == 'GND' and not z.GetIsRuleArea()]
    loose = [v for v in b.GetTracks() if v.GetClass() == 'PCB_VIA' and v.GetNetname() == 'GND'
             and not all(f.Contains(v.GetPosition()) for f in fills)
             and not any(t.GetClass() != 'PCB_VIA' and t.GetNetname() == 'GND' and t.HitTest(v.GetPosition())
                         for t in b.GetTracks())]
    for v in loose:
        b.Remove(v)
    print(f'removed {len(loose)} loose vias')
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(f'{NAME}.kicad_pcb')
LIBS['MountingHole'] = FP + 'MountingHole.pretty'
LIBS['TestPoint'] = FP + 'TestPoint.pretty'
# the folder's fp-lib-table is shared with build_board.py (whichever runs last): keep its entries, add ours
if os.path.exists('fp-lib-table'):
    for nick, uri in re.findall(r'\(name "([^"]+)"\)\(type "KiCad"\)\(uri "([^"]+)"\)', open('fp-lib-table').read()):
        LIBS.setdefault(nick, uri)
with open('fp-lib-table', 'w') as f:
    f.write('(fp_lib_table\n  (version 7)\n')
    for nick, uri in sorted(LIBS.items()):
        f.write(f'  (lib (name "{nick}")(type "KiCad")(uri "{uri}")(options "")(descr ""))\n')
    f.write(')\n')
for fp in b.GetFootprints():
    cy = fp.GetCourtyard(pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd)
    bb = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False, False)
    print(f'{fp.GetReference():4s}', xy(fp.GetPosition()), 'crtyd x', round(pcbnew.ToMM(bb.GetLeft()) - OX, 2),
          round(pcbnew.ToMM(bb.GetRight()) - OX, 2), 'y', round(OY - pcbnew.ToMM(bb.GetBottom()), 2),
          round(OY - pcbnew.ToMM(bb.GetTop()), 2))
print('saved')
