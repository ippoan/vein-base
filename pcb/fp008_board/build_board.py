"""FP008 USB board (f12): the Grow FP008 face / palm vein module (Hangzhou Grow, user manual V1.01) on a PC through one
USB-C cable: the PC sees the module's camera (UVC) and an RP2354A (USB CDC), both behind one hub. The RP2354A talks to
the module's UART (the same commands as the FP001S, EF AA), holds the keys, does the face-check exchange and takes
signed firmware over its serial port (A / B with fallback): the firmware is alc-app-s3's crates/fp001s-rp2354
(2026-11-21, user: the MCU does the serial OTA and the face-check exchange; f1..f5 had a CH340C and
the keys on the PC's TPM, 2026-11-19). Sound comes from the PC's own speakers (no audio on the board).
  - J1  USB-C (to the PC): VBUS -> 5V, CC1 / CC2 5.1 k (R1 / R2), D+ / D- through U2 (USBLC6-2SC6) to U3's upstream.
  - U3  CH334F (QFN-24 4x4) USB 2.0 hub, self-powered from 5V (V5 -> internal LDO -> VDD33 = HUB33), Y1 12 MHz (load
        caps inside the CH334). Pins (WCH CH334/CH335 datasheet V2.4, table 1-3, column 4F): DMU 14 / DPU 15,
        DM1 11 / DP1 12 -> the FP008's USB (camera), DM2 9 / DP2 10 -> U6, DM3 7 / DP3 8 -> J2, port 4 unused.
  - J2  USB-C receptacle (a device, e.g. a USB speaker; f12: at the top edge, opening +y) on hub port 3: VBUS = 5V straight (no switch,
        no fuse), CC1 / CC2 56 k to 5V (R3 / R4, Rp: default USB power), D+ / D- through U5 (USBLC6-2SC6).
        The PC port feeds everything: on a 500 mA USB 2.0 port leave the device ~250 mA.
  - U6  RP2354A (QFN-60 7x7, RP2350 with 2 MB flash inside, no radio) on hub port 2 (R107 / R108 27 R): UART0 GPIO0 TX
        -> FP008 RXD, GPIO1 RX <- FP008 TXD (115200 8N1), GPIO2 <- the FP008's IRQ (its infrared presence sensor;
        high = someone is there; f5 had it on the CH340C's CTS#). Its core (regulator L106 / C106 / C107 / C109 /
        R103, crystal Y106 with C103 / C104 / R102, the 100 nF decoupling) is Raspberry Pi's "RP2350A Minimal"
        layout as they drew it (rp_core.py, the data rp2350_core.json and the MIT licence, all here), their
        0.25 drills opened to 0.3. BOOTSEL (TP1: QSPI_SS through R110 1 k, short to TP2 GND at power-up), RUN (TP3,
        R111 10 k pull-up), SWD (TP4 SWDIO / TP5 SWCLK) are test pads on B, the outside, for the factory only.
  - U1  XC6206P332MR (SOT-23, 3.3 V LDO, 200 mA) 5V -> 3V3 for U6 (~50 mA at most: RP2350 at 150 MHz with USB ~30,
        the flash inside while writing ~15) and the FP008's sensor supply (pin 6, 60 uA): a quarter of its 200 mA,
        ~0.1 W in the SOT-23, and 3.3 V still out at VBUS 4.4 V (dropout ~0.1 V at 50 mA). No buck: that is for a module
        drawing its own ~400 mA from 3V3 (the FP001S); the FP008 runs on 5V.
  - J3  Molex PicoBlade 53398-0871 (MX1.25 8P, vertical SMD, LCSC C471413; f7) for the FP008 cable, the module's pins
        (manual 1.3.2): 1 VCC 4.5-15 V (5V), 2 GND, 3 TXD (module out), 4 RXD (module in), 5 IRQ, 6 sensor VCC (3V3),
        7 D+, 8 D-. CHECK THE CABLE BEFORE ORDERING (pin 1 on pin 1).
  - D1 + R5: 3V3 power LED.
  f3 (2026-11-19, user): the board is the FP008's back lid. Its outline is the module's rear body (manual 1.3.1:
  55.45 x 34.45, drawn as a rounded rectangle, corners R12 -- the real corner shape is to be checked), screwed to the
  module's four rear screw holes H1..H4 (read off the manual's rear drawing then; f8 below).
  f5 (2026-11-20, user: no tongue): the outline is the rear body only. J1 (-x end) and J2 (+x end) face a window
  each (WIN), the L adapters' bodies go up through them and their elbows sit in the module's rear recess (~5.1 deep
  needed). The parts moved around the two (U4 at the bottom, J3 at the top centre); U3's exposed pad has vias.
  f4 (2026-11-20, user): the parts face the module (F = inside; one side, so still JLC Economic), only the cables come
  out. The outline gets a tongue on -x (to XT, |y| <= TY) past the module's rear body; J1 / J2 sit side by side under
  it (13.5 apart for two plugs), openings -x, wholly outside the body (asserted), and the cables take an L-shaped
  (90 deg) adapter at the plug. The parts keep KEEP clear of the screw bosses (asserted); J3 sits inside at the top
  centre and its cable goes straight to the module's own 8P socket (no slot). The module's rear recess has to take the
  parts (up to 3.3; J3 from f7 higher, below): measure it before ordering.
  5V load: FP008 200 mA + hub ~30 mA + RP2354A ~50 mA + whatever is on J2.
Board coords (KiCad's, seen from the F side = from inside the module, so mirrored from behind): origin = the FP008's
centre, its UP up, J3 at the top centre; from f8 J1 / J2 at the bottom centre over their windows (f9: one notch), U6 (the RP2354A and
its core) at the left end, the hub and the LDO at the right end (f5..f7: J1 / J2 at the -x / +x ends).
f6 (2026-11-21): the outline, holes, windows, J1 / J2 / J3 and the parts' height as f5; the CH340C (U4, C4) gone.
f7 (2026-11-21, user: "まず縦して"): J3 is the vertical PicoBlade 53398-0871 (was f6's horizontal PicoBlade 8P at (0, 12.6),
  opening +y), turned 0 at (0, 9.85): the pad row up, the MP pads down, pin 1 at -x; pins and nets unchanged,
  rerouted. The plug goes in straight from the module's side. The module's own 8P socket is at the top edge by the wall
  (user: "端じゃなければ関係ない"), so J3 sits just under its place (taken as f6's J3 housing SOCK, x +-7.58, y 11.0..15.2):
  J3's housing x +-7.58, y 7.25..10.95, 0.05 under it (asserted). The footprint is KiCad's with the courtyard
  tightened to 0.1 (vein_base.pretty) to fit between SOCK and the RP2354A core; C8 moved under J3's pin 1 (-5.0, 4.6).
  Heights over the board: the housing 4.7 (JLC's Z height for C471413), the mated 51021 plug ~5.7 (as the 4P
  53398-0471 on the station boards), the wires' bend over it ~1.8: J3 is now the tallest part (the rest up to 3.3), so
  the module's rear recess has to take ~7.5 there -- not known, measure it before ordering.
f8 (2026-11-23, the maker on the real module): the screw holes H1..H4 are M3 (MountingHole_3.2mm_M3; the module takes
  M3 x 6 through its bracket's inner holes), at (+-18.15, +-12.5): y 25 apart from the maker's answer (the bracket's
  inner two holes); x 36.3 measured on the manual's rear drawing (1.3.1, scanned at 300 dpi, the scale set so that
  the holes' y comes to 25; +-0.2), f7's 36.7 was too wide. The holes are drilled 3.4 (M3 loose) for that +-0.2:
  KiCad's MountingHole_3.2mm_M3 (NPTH, no copper) with its drill and hole size set to 3.4. Parts, pads and windows 3.5
  from a hole's centre (KEEP), the holes 3.0 inside the outline (the M3 head 5.5), all asserted.
  The module's bracket (metal, 7.5 wide, 44 long, on the same M3 x 6) is used (user): it lies on B over each hole's
  x +-3.75 across the whole board, so (user, 2026-11-23) the windows moved from the -x / +x ends to the bottom edge
  (-y, opposite J3), side by side between the brackets (x -13.9..-0.5 / 0.5..13.9, y -15.5..-6.7: BAND_CLR off the
  band, EDGE off the outline, asserted), J1 (PC) / J2 (device) on F over them at (-+7.2, -3.65), openings -y. No bare
  copper on B under the band (asserted; U6's exposed pad's thermal vias tented on B).
  The parts on F keep WALL 1.5 off the outline: they sit on the module's rear wall there (its thickness not measured).
  The core then fits only at the left end, as a block (U6 at (-20.7, -0.6), unturned): with the crystal 12.4 below the
  chip it fitted nowhere, so (user) nine of its parts are re-placed by this script and routed by freerouting: the
  crystal X1 (Y106), C3 / C4 (C103 / C104), R2 (R102) and C10 / C18 (C110 / C118) close under the chip's XIN / XOUT
  pins (pin 23's copied 1V1 track and via kept; a B.Cu keepout under the crystal: no other signal under it), and the
  left side's decoupling C8 / C13 / C15 (C108 / C113 / C115) upright by their pins (C108 upside down: 1V1 to pin 6);
  their copied tracks / vias and the crystal's GND zone are left out (rp_core.Core's moved / drop_boxes). The hub, its
  crystal and caps, the LDO and its caps at the right end; J1 / J2's ESD, CC resistors and caps, C8 and D1 in the strip
  over J1 / J2; the test pads a column on B right of the left bracket (x -11.9).
  Routing: freerouting 2.4.1 (5 runs; the fourth kept as fp008_board.ses) left FPTX / IRQ (the core's GPIO1 / 2 face the
  left edge, the way round the core to J3 is full) and RXO2 (C104) unrouted. HAND / HAND_VIA add them, locked, after the
  .ses: the pins' escapes measured by hand (FPTX down to B through the gap between C113 and C108, IRQ / FPRX past it on
  F), FPRX taken off the .ses and the rest of the three to J3 from a grid A* router (0.025 grid, clearance 0.12, holes
  0.25) written out as points; the .ses's GND / 3V3 / 1V1 tracks round the left side's pins are taken out (the pours and
  the 3V3 area over the core join those pads) and their dangling remains pruned. DRC clean.
f9 (2026-11-23, user: "この基盤の線いる？" / "いらないでしょ"): f8's two bottom windows are opened to the outline as one
  notch (NOTCH, x -13.9..13.9, from the bottom edge up to y -6.7, inner corners R0.5 for JLC's router; it meets the
  bottom edge on its straight part, so the outer corners are square). The 1.5 of board below the windows and the 1.0
  between them are gone; Edge.Cuts is one closed loop. J1 / J2 and every other part, the holes and the routing are as
  f8 (nothing ran through the removed strips). F parts keep WALL off the rear body's outline (BODY) only: under the
  notch is the module's recess, and J1 / J2 keep their fronts 0.3 past the notch's top as over f8's windows.
f10 (2026-11-23, the maker measured the real module: the holes' x spacing "about 37", the drawing gave 36.3; user: slots):
  H1..H4 are NPTH oval slots SLOT_L 4.25 (x) x HOLE_D 3.4 (y) centred at (+-18.575, +-12.5): an M3 goes in anywhere with
  its centre on |x| HX0 18.15..HX1 19.0 (A = 36.3..38.0), y +-12.5 as f8 (the maker's 25). KEEP, the bracket's band
  (|x| 14.4..22.75) and the holes' 3.0 off the outline are taken from that whole line (hole_d), not one centre.
f11 (2026-11-26, user measured the real module with calipers; user: "無駄に穴広げる必要なくない？"): the module's
  holes are plain pilot holes for the bracket's screws, which are the supplied self-tapping ones: nominal 2 (head 3.2,
  7.9 overall, so 2 x 6), bigger than the holes. The board goes between the bracket and the module, so they become
  2 x 8 (6 + the board's 1.6), heads on the bracket. Hole pairs measured closed (inner edges) / spread (outer edges):
  y 22.4 / 26.9, x 34.3 / 38.5; their means 24.65 / 36.4 are short by the jaws' back thickness t (fitting y to the
  maker's 25 gives t ~0.35, x ~36.75). So H1..H4 are round again, at (+-HX 18.35, +-12.5) (A 36.7), drilled HOLE_D 2.4
  (M2 loose: a 2.0 screw is free for +-0.2, A 36.3..37.1, y 24.6..25.4): KiCad's MountingHole_2.2mm_M2 with its drill
  set to 2.4. The hole lies inside f10's slot, so every clearance (KEEP, the bracket's band, FPRX round it) only grows.
  Depths into the module, from the rim the board sits on (user's caliper, 2026-11-26): the 8P socket's top 10.9 (J3,
  its plug and the wires' bend 7.5: 3.4 to spare), a heat sink near one end 4.4 (the parts on F, up to 3.3: 1.1 to
  spare).
f12 (2026-11-26, user: J2 elsewhere): the heat sink is at the bottom edge's left (board x -14.4..-4.7, y -14.2..-5.6,
  from a straight photo scaled on the four holes, +-1), under J1's adapter, and an "up-down" L adapter (the product's
  drawing: body 12 x 7 x 21, the plug 8 out of its side ~6 from one end) reaches ~7.6 under the board: 3.2 into it. So
  J1 (PC) moved to the bottom edge's right (x 7.3, opening -y, NOTCH_B x 0.7..13.9) and J2 (device) to the top edge's left
  (x -7.5, turned 180, opening +y, NOTCH_T): the two cannot share an x (a receptacle with its pads 9.4 deep and the
  adapter's ~8 in front of it, twice, is more than the board's 34). The module's 8P socket is in the middle (x -7..7,
  y 0.4..4.4; f6..f11 took it by the top wall): J3 sits right of the middle over J1 (7.5, 5.9), its plug clear of the
  socket by 3.4. J1's ESD / CC / bulk, J2's and the BOOT / RUN resistors moved to the free bottom-left (over the heat
  sink: up to 3.3 high, 1.1 under it), the test pads to a row on B along the bottom edge, D1 and the labels to the
  free top-right. f8..f11's hand routes from the core's left pins to J3 are gone: the pins' escapes (HAND) go into the
  DSN as fixed wiring and freerouting 2.4.1 did the rest (one run; it reports zone-joined nets as unrouted); the .ses
  is taken whole. build_3d.py asserts the adapters (the product's size) clear the board, the module's wall and heat
  sink and the parts, and the parts clear the heat sink.
f13 (2026-11-27, user: the FP008 goes on a monitor's top on a clip mount -- spring jaws, an angle knob, a 1/4"-20 stud
  on top): the board grows above the module's rear body to YE 33 (corners R2; f5's "no tongue" dropped for the top),
  and the extension takes J2 (device, x -15.5), the mount hole MOUNT (0, 25.5) and J1 (PC, x 15.5) in a row. The hole is a
  6.5 NPTH (MountingHole_6.5mm): the clip's stud from outside (B), a thin nut (11.1 across flats, 4 thick) on F. Nothing
  within MOUNT_KEEP 7.0 of it on either side (a keepout rule area for tracks, vias and the pours; asserted for parts,
  pads, tracks, vias and the pour). The nut sits 1.86 over the module's outer top (17.225): it and the stud's tip meet
  nothing in the module (build_3d.py asserts). J1 / J2 open at the top edge for straight plugs, the cables up to the
  monitor's back (f5..f12's L adapters and notches gone), 3.0 more than MOUNT_KEEP off the hole (user: room round it);
  their ESD / CC / bulk under each, in the extension (F parts: WALL off the body's wall inside it, 0.3 off its outer face
  outside it, never across). The hole cannot go in the top middle with J1 / J2 beside it on the module's top edge: a
  USB-C 12.32 off the hole puts its notch's outer side at |x| 18.9, over the bracket's band and the holes H3 / H4.
  The body's inside was placed by the user in the placement editor (.claude/skills/board-placement/): the core to the
  right end (RP; the hand escapes HAND move with it), the hub with its crystal, caps, the LDO and R5 turned 270 about
  U3 to the left (hub()), J3 at the top middle, C8 / D1 / R110 / R111 by it, the test pads a row on B in the middle.
  freerouting (the first run's .ses kept) left U6's pin 6 (1V1), U5's 5V and SWDIO: HAND_ABS, fixed wiring. SWDIO (pin 25)
  is boxed in by SWCLK's and RUN's escapes and the core's 0.6 1V1 track on B: a via in under the chip (in the 3V3 ring),
  on B down right of RUN to TP4, taken out of the row to (13.0, -13.0) (TP_AT).
f15 (2026-12-05, user on f13's real board: only self-tapping screws go into the module, the 2.4 holes were too small,
  tracks ran 0.4 off H2's / H3's edge and the pour 0.25 off every hole's, and A a hair narrow): H1..H4 drilled HOLE_D 3.4
  at (+-18.4, +-12.5) (A 36.8), and no tracks, vias or pours (F and B) within HOLE_CU 4.0 of their centres (the parts'
  courtyards and pads stay KEEP 3.5: the copied core's R108 / L106 pads are 3.89 / 3.96 off H4): keepout rule areas (also in the DSN) and asserted. H3's ring meets the B.Cu keepout under the
  crystal, so TP3 / TP4 / TP5 (RUN / SWDIO / SWCLK) moved from the row to a column right of the core past the bracket's
  band (x 25.0, TP_AT; SWDIO's hand route on B gone, only its escape and via kept), and the core (RP) 1.0 left and 0.6
  down: R107 / R108's outer pads (USB D+ / D-) were boxed in under H4's ring (D- now drops to them by a via between R108
  and the ring); rerouted (freerouting 2.4.1, the first run kept). Left by it: 5V (J3 pin 1 to J1's side, 3 vias)
  and U6's pin 11 (3V3), fixed from a grid A* on the routed board (HAND_ABS); C104's GND pad joins the core's GND pour
  solid (H3's ring cut its spokes).
Routing comes from freerouting and is kept in fp008_board.ses (the board file itself is always generated):
    python3 build_board.py dsn   # placement only -> .dsn (freerouting 2.4.1 -> .ses)
    python3 build_board.py       # placement + tracks / vias from the .ses -> fp008_board.kicad_pcb
Run with KiCad's python from pcb/fp008_board/.
"""
import math, os, re, sys
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from kicad_ses import import_ses, prune_dangling  # noqa: E402
sys.path.insert(0, HERE)
from rp_core import Core  # noqa: E402

REV = 'f15'
NAME = 'fp008_board'
FP = '/usr/share/kicad/footprints/'
OX, OY = 100.0, 100.0
mm = pcbnew.FromMM

X0, X1, Y0, Y1 = -27.5, 27.5, -17.0, 17.0          # the FP008's rear body 55.45 x 34.45, a hair inside
RC = 12.0                                           # corner radius (guess from the drawing)
# f11 (2026-11-26, user's caliper on the real module: A ~36.4..36.9, y ~25): round holes for the supplied nominal 2
# self-tapping screws (2 x 8 through the bracket and the board). f10's slots (HX0 18.15..HX1 19.0, M3 3.4) are gone;
# HX0 = HX1 keeps the slot code (SLOTS, hole_d) as a point per hole.
HX0 = HX1 = 18.4                                    # |x| of a hole's centre (A 36.8; f15, user: 36.7 a hair narrow)
HY = 12.5                                           # |y| (the maker's 25)
HOLE_D = 3.4                                        # f15: the self-tapping screws (2.4 was too small, user 2026-12-05)
SLOT_L = HX1 - HX0 + HOLE_D                         # = HOLE_D: round
SLOTS = [(sx * HX0, sx * HX1, sy * HY) for sx in (-1, 1) for sy in (-1, 1)]   # (x a, x b, y): the line a centre runs on
SLOTS = [(min(a, c), max(a, c), y) for a, c, y in SLOTS]
HOLES = [((a + c) / 2, y) for a, c, y in SLOTS]     # the holes' centres (+-18.4, +-12.5): the footprints' places


def hole_d(L, T, Rr=None, B=None):
    """The least distance from a point (L, T) -- or a box L..Rr, T..B -- to the lines the screws' centres run on
    (f10: KEEP is measured from these, not from one centre). Box: hole_d(L, T, R, B)."""
    if Rr is None:
        Rr, B = L, T
    return min(math.hypot(max(L - b_, 0, a_ - Rr), max(T - y_, 0, y_ - B)) for a_, b_, y_ in SLOTS)


# f13 (2026-11-27, user: the FP008 goes on the monitor's top on a clip mount whose 1/4"-20 stud goes through the board,
# a nut on F; the cables go up to the monitor's back): the board grows above the module's rear body (f5's "no tongue"
# dropped for the top only). The extension (y 17.2..YE, outside the module) takes J2 (device, -x), the mount hole
# (MOUNT, 6.5 NPTH) and J1 (PC, +x) in a row, the USB-C openings +y at the top edge for straight plugs: no L adapters,
# no notches (f5..f12's windows / notches gone). The hole sits clear above the module (the nut's corners MOUNT_NUT
# off the body's outer top 17.225), so the nut and the stud's tip meet nothing in the module; nothing (parts, pads,
# copper, F and B) within MOUNT_KEEP of it. J1 / J2 MOUNT_KEEP + 3.0 off it (user: more room round the hole), their ESD /
# CC / bulk under each, also in the extension. The rest of the board (inside the body) is f12's.
HS = (-14.4, -4.7, -14.2, -5.6)                     # the module's heat sink under the board (x0, x1, y0, y1; f12)
BODY_TOP = 17.225                                   # the module's rear body's outer top (34.45 / 2)
YE = 33.0                                           # the board's top edge (f13)
RT = 2.0                                            # the extension's corner radius
MOUNT = (0.0, 25.5)                                 # the 1/4" mount hole's centre (f13, user's placement)
MOUNT_D = 6.5                                       # 1/4"-20 (6.35) loose, NPTH
MOUNT_NUT = 12.82 / 2                               # a 1/4"-20 thin nut: 11.1 across flats, its corners' radius 6.41
MOUNT_T = 4.0                                       # the nut's thickness; the stud's tip ~6 under the board
MOUNT_KEEP = 7.0                                    # nothing within this of the hole's centre, F and B
JX = 15.5                                           # |x| of J1 / J2 (f13: MOUNT_KEEP + 3.0 off the hole)
assert MOUNT[1] - MOUNT_NUT >= BODY_TOP + 0.3, 'the nut over the module'
assert MOUNT[1] + MOUNT_NUT <= YE - 1.0, 'the nut off the board'
BAND_CLR = 0.5                                      # bare copper on B off the bracket's band
BRACKET_Y = 22.0                                    # the bracket (44 long, centred: the holes 25 / 35 apart) ends at |y| 22
KEEP = 3.5                                          # parts' courtyards clear of each screw hole's centre (M3 head 5.5, its boss; f4, f8)
HOLE_CU = 4.0                                       # f15 (user): no tracks, vias, pours (F and B) within this; pads KEEP
WALL = 1.5                                          # F parts' courtyards off the outline: the module's rear wall (f8; measured 1.4, 2026-11-26: 0.1 to spare)


def outline(n=10, ext=True):
    """The board's outline as a closed list of points (anticlockwise): the rear body's rounded rectangle (R12) at the
    bottom; with ext (f13) its sides straight up to the top edge YE, corners RT."""
    pts = []
    top = ((X1 - RT, YE - RT, 0, RT), (X0 + RT, YE - RT, 90, RT)) if ext else \
        ((X1 - RC, Y1 - RC, 0, RC), (X0 + RC, Y1 - RC, 90, RC))
    for cx, cy, a0, r in ((X1 - RC, Y0 + RC, -90, RC),) + top + ((X0 + RC, Y0 + RC, 180, RC),):
        for k in range(n + 1):
            t = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return pts


OUTLINE = outline()
BODY = outline(ext=False)                           # the rear body's outline: the module's wall under it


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


def inside(x, y, m=0.0, win=True):
    """(x, y) on the board and at least m from its edges; with win False, inside the rear body's outline (BODY)."""
    pts = OUTLINE if win else BODY
    return in_poly(pts, x, y) and edge_d(pts, x, y) >= m


def mount_d(L, T, Rr=None, B=None):
    """The least distance from a point / box to the mount hole's centre (f13)."""
    if Rr is None:
        Rr, B = L, T
    return math.hypot(max(L - MOUNT[0], 0, MOUNT[0] - Rr), max(T - MOUNT[1], 0, MOUNT[1] - B))


BRACKET = sorted({(a - 3.75, c + 3.75) for a, c, _ in SLOTS})   # the bracket's band on B (f8), over the slot (f10)
assert all(MOUNT[0] + MOUNT_KEEP <= bx0 or MOUNT[0] - MOUNT_KEEP >= bx1 for bx0, bx1 in BRACKET), 'mount hole on the bracket'
assert mount_d(*HS) >= MOUNT_KEEP, 'mount hole over the heat sink'
assert inside(MOUNT[0], MOUNT[1], MOUNT_NUT + 1.0 - 1e-6), 'the nut off the board'


POS = {}                                            # ref -> (x, y, rot), overriding the places below


def P(x, y):
    return pcbnew.VECTOR2I(mm(OX + x), mm(OY - y))


def xy(v):
    return (round(pcbnew.ToMM(v.x) - OX, 3), round(OY - pcbnew.ToMM(v.y), 3))


b = pcbnew.BOARD()
ds = b.GetDesignSettings()
ds.SetCopperLayerCount(2)
ds.SetBoardThickness(mm(1.6))
nc = ds.m_NetSettings.m_DefaultNetClass
nc.SetClearance(mm(0.12)); nc.SetTrackWidth(mm(0.2))   # 0.2 / 0.12: the CH334F's 0.5 pitch, the minimal design's core (0.127)
nc.SetViaDiameter(mm(0.6)); nc.SetViaDrill(mm(0.3))

nets = {}
for n in ['GND', '5V', '3V3', 'HUB33', 'CC1', 'CC2', 'UDP', 'UDN', 'XI', 'XO', 'FPDP', 'FPDM', 'SDP', 'SDN',
          'FPTX', 'FPRX', 'IRQ', 'LEDA', 'DCC1', 'DCC2', 'D3P', 'D3N', 'J2P', 'J2N',
          '1V1', 'VAVDD', 'VLX', 'RXI', 'RXO', 'RXO2', 'RDP', 'RDM', 'RUN', 'SWDIO', 'SWCLK', 'QSS', 'BOOT']:
    ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); nets[n] = ni

LIBS = {}
LOCAL = os.path.join(HERE, '..', 'vein_base.pretty')     # the repo's own footprints (nickname vein_base)


def load(lib, name, ref, value, x, y, rot=0):
    path = LOCAL if lib == 'vein_base.pretty' else FP + lib
    fp = pcbnew.FootprintLoad(path, name)
    nick = lib.removesuffix('.pretty')
    LIBS[nick] = '${KIPRJMOD}/../vein_base.pretty' if lib == 'vein_base.pretty' else FP + lib
    fp.SetFPID(pcbnew.LIB_ID(nick, name))
    fp.SetReference(ref); fp.SetValue(value)
    b.Add(fp)
    x, y, rot = POS.get(ref, (x, y, rot))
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
    size = '0805_2012' if value in ('10uF', '22uF') else '0603_1608'
    return two('Capacitor_SMD.pretty', f'C_{size}Metric', ref, value, a, c, x, y, rot)


USB_GND = {'A1': 'GND', 'A12': 'GND', 'B1': 'GND', 'B12': 'GND', 'S1': 'GND'}

# ======== J1 USB-C (the PC; power and data) -> U2 ESD -> U3 hub ========
J1 = load('Connector_USB.pretty', 'USB_C_Receptacle_HRO_TYPE-C-31-M-12', 'J1', 'USB-C (PC)', JX, YE - 3.05, 180)   # f13: the top edge, +y
wire(J1, {**USB_GND, 'A5': 'CC1', 'B5': 'CC2', 'A4': '5V', 'A9': '5V', 'B4': '5V', 'B9': '5V',
          'A6': 'UDP', 'B6': 'UDP', 'A7': 'UDN', 'B7': 'UDN'})
R('R1', '5.1k', 'CC1', 'GND', JX - 3.5, 21.2, 90)       # f13: J1's parts under it, in the extension
R('R2', '5.1k', 'CC2', 'GND', JX + 3.5, 21.2, 90)
U2 = load('Package_TO_SOT_SMD.pretty', 'SOT-23-6', 'U2', 'USBLC6-2SC6', JX, 21.2, 90)
wire(U2, {'1': 'UDP', '6': 'UDP', '3': 'UDN', '4': 'UDN', '2': 'GND', '5': '5V'})
C('C5', '10uF', '5V', 'GND', JX + 6.0, 21.2, 90)          # VBUS bulk at J1

# f13 (user's placement, 2026-11-27): the hub, its crystal and caps, the LDO and its caps and R5 keep f12's places
# relative to U3 (f12 at (17.5, -1.0)), turned HUB_ROT about it and moved with it to HUB (the left; the core went right)
HUB, HUB_ROT, HUB0 = (-15.4, 4.3), 270, (17.5, -1.0)


def hub(x, y, rot):
    t = math.radians(HUB_ROT)
    dx, dy = x - HUB0[0], y - HUB0[1]
    return (round(HUB[0] + dx * math.cos(t) - dy * math.sin(t), 3), round(HUB[1] + dx * math.sin(t) + dy * math.cos(t), 3),
            (rot + HUB_ROT) % 360)


U3 = load('Package_DFN_QFN.pretty', 'QFN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm', 'U3', 'CH334F', *hub(17.5, -1.0, 180))
wire(U3, {'25': 'GND', '3': 'XO', '4': 'XI', '9': 'SDN', '10': 'SDP', '11': 'FPDM', '12': 'FPDP',
          '7': 'D3N', '8': 'D3P', '14': 'UDN', '15': 'UDP', '19': '5V', '20': 'HUB33'})
ux, uy = xy(U3.GetPosition())
for dx in ((-0.7, 0.7) if 'dsn' in sys.argv[1:] else ()):   # U3's exposed pad (its only GND) to the B.Cu pour:
    for dy in (-0.7, 0.7):                                   # vias in the pad, kept in the .ses with the routing
        v = pcbnew.PCB_VIA(b); v.SetPosition(P(ux + dx, uy + dy)); v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3))
        v.SetNet(nets['GND']); b.Add(v)
XTAL = load('Crystal.pretty', 'Crystal_SMD_3225-4Pin_3.2x2.5mm', 'Y1', '12MHz', *hub(18.0, 3.6, 0))   # f12: 0.5 right, off J3
wire(XTAL, {'1': 'XI', '3': 'XO', '2': 'GND', '4': 'GND'})
C('C1', '1uF', '5V', 'GND', *hub(21.6, -1.5, 90))       # V5 (pins 19 / 20)
C('C2', '10uF', 'HUB33', 'GND', *hub(23.4, 0.0, 90))             # VDD33
C('C3', '100nF', 'HUB33', 'GND', *hub(21.6, 1.7, 90))

# ======== U6 RP2354A on hub port 2 (f6): UART0 to the FP008, its IRQ on GPIO2; U1 3.3 V LDO ========
# The chip with its core regulator, crystal, decoupling and USB series resistors is Raspberry Pi's "RP2350A Minimal"
# layout, footprints, tracks, vias and zones (rp_core.py here, the data in
# rp2350_core.json here, MIT: rp2350_core_LICENSE.txt here). Refs: U1 -> U6, L1 -> L106,
# X1 -> Y106, Cn / Rn -> C1nn / R1nn.
RP0 = (-20.7, -0.6)                                 # U6's origin f8..f12 (the left end); HAND below is written for it
RP = (16.7, -0.1)                                   # f13 (user's placement): the right end, unturned; f15: 1.0 left and 0.6 down,
#   off H3's / H4's HOLE_CU rings (R107 / R108's outer pads, USB D+ / D-, had no way out under H4's: D- drops by a via
#   between R108 and the ring)
# f8: the crystal X1 (Y106), its caps C3 / C4 (C103 / C104), XOUT's R2 (R102) and the decoupling C10 / C18 (C110 /
# C118) re-placed close under the chip's XIN / XOUT pins (the minimal design has the crystal 12.4 below the chip: the
# core so did not fit beside the windows anywhere; 2026-11-23 user: re-place the crystal's parts only), routed by
# freerouting with a keepout under them on B.Cu (no other signal under the crystal). The copied tracks / vias below the
# chip (core y > 4.35: XIN, XOUT, XOUT2 and those parts' supplies) and the crystal's GND zone are left out; the 3V3 area
# over the core ends above the crystal.
# The left side's decoupling C8 / C13 / C15 (C108 / C113 / C115, 6.5 left of the chip's centre) re-placed too, upright
# right by their pins (2026-11-23 user): the core's left end then keeps WALL off the outline.
# Core coordinates (U6's, y down; the chip's XIN / XOUT side at y 3.45, XIN 21 at x -0.8, XOUT 22 -0.4, 1V1 23 0.0,
# SWCLK / SWDIO / RUN 24..26 0.4..1.2, 3V3 30 2.8): the crystal to the XIN side (pad 1 = XIN at its XIN-side top corner,
# pad 3 = XOUT2 at the far bottom corner) with C3 by pad 1, C4 under pad 3; R2 under XOUT; pin 23's copied 1V1 track and
# via kept, C10 under that via; C18 by the 3V3 pin 30; SWCLK / SWDIO / RUN leave between the 1V1 via and C18.
XTAL_MOVED = {'X1': (-2.4, 6.6, -90.0), 'C3': (-4.4, 5.5, 90.0), 'C4': (-1.55, 8.9, 0.0),
              'R2': (-0.5, 5.4, -90.0), 'C10': (0.2, 7.05, -90.0), 'C18': (3.0, 4.75, -90.0),
              'C13': (-4.5, -3.45, 90.0), 'C8': (-4.5, -0.4, -90.0), 'C15': (-4.5, 1.2, 90.0)}
XTAL_BOX = (-4.9, -0.1, 4.6, 9.3)                    # core coordinates (y down) round the crystal: the B.Cu keepout
core = Core(b, nets, RP, moved=XTAL_MOVED, drop_nets=('/XIN', 'Net-(C4-Pad1)'),
            drop_boxes=[(-99, -0.1, 4.35, 99), (0.35, 99, 4.35, 99), (-99, -3.5, -99, 99)],
            box=(-7.6, 8.2, -8.6, 4.1), net_map={'/USB_D+': 'SDP', '/USB_D-': 'SDN',           # R7 / R8's outer pads: the hub's port 2
                          '/GPIO0': 'FPRX', '/GPIO1': 'FPTX',          # UART0 TX -> the FP008's RXD, RX <- its TXD
                          '/GPIO2': 'IRQ',                             # the FP008's IRQ (high = someone is there)
                          '/RUN': 'RUN', '/SWD': 'SWDIO', '/SWCLK': 'SWCLK', '/QSPI_SS': 'QSS'})
U6 = core.place()
xk = pcbnew.ZONE(b); xk.SetIsRuleArea(True); xk.SetDoNotAllowTracks(True); xk.SetDoNotAllowVias(False)   # f8: no
xk.SetDoNotAllowCopperPour(False); xk.SetDoNotAllowPads(False); xk.SetDoNotAllowFootprints(False)          # signal on B
xk.SetLayer(pcbnew.B_Cu); xko = xk.Outline(); xko.NewOutline()                                             # under the crystal
for cx_, cy_ in ((XTAL_BOX[0], XTAL_BOX[2]), (XTAL_BOX[1], XTAL_BOX[2]), (XTAL_BOX[1], XTAL_BOX[3]), (XTAL_BOX[0], XTAL_BOX[3])):
    q_ = core.P(cx_, cy_); xko.Append(q_.x, q_.y)
b.Add(xk)
U6.SetValue('RP2354A')
# f15: H3's HOLE_CU ring cuts C104's GND pad's spokes on its outer side (starved_thermal): that pad joins the core's GND
# pour solid, as the 3V3 pour does the RP2354A's pads (rp_core)
for f_ in b.GetFootprints():
    if f_.GetReference() == 'C104':
        for p_ in f_.Pads():
            if p_.GetNetname() == 'GND':
                p_.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
for p in U6.Pads():                                 # f8: the core sits under the left bracket: the exposed pad's thermal
    if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:   # vias (GND) tented on B (no bare copper under the bracket)
        ls = p.GetLayerSet(); ls.RemoveLayer(pcbnew.B_Mask); p.SetLayerSet(ls)
# BOOTSEL / RUN / SWD on test pads on B (the outside: reached with the board on the module), for the factory only:
# BOOT = QSPI_SS through R110 1 k (the minimal design's R6), shorted to GND at power-up for the ROM's USB boot; RUN
# pulled up by R111 10 k
R('R110', '1k', 'QSS', 'BOOT', 5.95, -4.7, 90)            # f13: by the core's QSPI side
R('R111', '10k', '3V3', 'RUN', 7.65, -4.7, 90)
TP = [('TP1', 'BOOT'), ('TP2', 'GND'), ('TP3', 'RUN'), ('TP4', 'SWDIO'), ('TP5', 'SWCLK')]
TPX, TPY, TPP = -1.3, -10.3, 2.6                    # f13 (user's placement): a row on B in the middle (x TPX + TPP * i)
# The module's mounting bracket (metal, 7.5 wide, on the same M3 x 6) lies on B over |x - hole x| <= 3.75 across the whole
# board (f8, the maker 2026-11-23): no bare copper on B under it but the holes and J1 / J2's shell legs (GND). The row
# moved +x by 0.45 (TPX -14.0 -> -13.55) to take TP1 out of it (the track ends from f7's .ses still inside the pads)
# f15: H3's HOLE_CU ring meets the B.Cu keepout under the crystal (XTAL_BOX), so RUN / SWDIO / SWCLK have no way down to
# the row (f13 put SWDIO's pad at (13.0, -13.0)): the three go right of the core, a column past the bracket's band (x
# 25.0), in the order their escapes come out (SWDIO at the top); the labels above each, >= 3.2 apart
TP_AT = {'TP4': (25.0, -0.6), 'TP3': (25.0, -3.8), 'TP5': (25.0, -7.0)}   # 1.3 off the core's copied GND via (23.6, -4.1)
for i, (ref, n) in enumerate(TP):
    tx_, ty_ = TP_AT.get(ref, (TPX + TPP * i, TPY))
    t = load('TestPoint.pretty', 'TestPoint_Pad_D1.5mm', ref, n, tx_, ty_)
    assert all(tx_ + 0.75 <= x0 or tx_ - 0.75 >= x1 for x0, x1 in BRACKET), (ref, 'under the bracket')
    t.Flip(t.GetPosition(), False)                  # B: the outside
    wire(t, {'1': n})
    t.SetAttributes(t.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_EXCLUDE_FROM_BOM)   # copper only
    t.Reference().SetVisible(False)                 # the row is labelled by the silk beside it
U1 = load('Package_TO_SOT_SMD.pretty', 'SOT-23', 'U1', 'XC6206P332MR', *hub(17.0, -6.0, 0))
wire(U1, {'1': 'GND', '2': '3V3', '3': '5V'})                              # 1 VSS, 2 VOUT, 3 VIN
C('C6', '1uF', '5V', 'GND', *hub(21.6, -4.6, 0))
C('C7', '1uF', '3V3', 'GND', *hub(21.6, -6.2, 0))
two('LED_SMD.pretty', 'LED_0603_1608Metric', 'D1', 'PWR (3V3)', 'GND', 'LEDA', 9.1, 13.6, 90)   # f13: by J3   # 1 = K, 2 = A
R('R5', '1k', '3V3', 'LEDA', *hub(21.6, -7.8, 0))

# ======== J2 USB-C (a device on hub port 3; f12: the top edge, opening +y; f13: the extension's left) ========
J2 = load('Connector_USB.pretty', 'USB_C_Receptacle_HRO_TYPE-C-31-M-12', 'J2', 'USB-C (device)', -JX, YE - 3.05, 180)
wire(J2, {**USB_GND, 'A5': 'DCC1', 'B5': 'DCC2', 'A4': '5V', 'A9': '5V', 'B4': '5V', 'B9': '5V',
          'A6': 'J2P', 'B6': 'J2P', 'A7': 'J2N', 'B7': 'J2N'})
R('R3', '56k', '5V', 'DCC1', -JX + 3.5, 21.2, 90)          # f13: J2's parts under it, in the extension
R('R4', '56k', '5V', 'DCC2', -JX - 3.5, 21.2, 90)
U5 = load('Package_TO_SOT_SMD.pretty', 'SOT-23-6', 'U5', 'USBLC6-2SC6', -JX, 21.2, 90)
wire(U5, {'1': 'D3P', '6': 'J2P', '3': 'D3N', '4': 'J2N', '2': 'GND', '5': '5V'})
C('C9', '10uF', '5V', 'GND', -JX - 6.0, 21.2, 90)         # VBUS at J2
for j in (J1, J2):                                  # each USB-C's two 5V pad pairs (A4 / B9, A9 / B4) tied by a via
    # beside each and B.Cu between them, as f6's routing had them at J2 (f7's freerouting left them apart): locked, so
    # written into the DSN as fixed wiring (freerouting does not give fixed wiring back in the .ses: added here in both
    # runs). 1.18 from the pad centre: the via 0.15 clear of the pad's inner end
    (xa, ya), (xb, yb) = (xy(q.GetPosition()) for q in j.Pads() if q.GetNumber() in ('A4', 'A9'))
    yv = ya - 1.18                                  # f8: the pad row along x, the vias inward (f13: both turned, -y)
    for (x0, y0), (x1, y1), lay in (((xa, ya), (xa, yv), pcbnew.F_Cu), ((xb, yb), (xb, yv), pcbnew.F_Cu),
                                    ((xa, yv), (xb, yv), pcbnew.B_Cu)):
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(x0, y0)); t.SetEnd(P(x1, y1)); t.SetWidth(mm(0.5))
        t.SetLayer(lay); t.SetNet(nets['5V']); t.SetLocked(True); b.Add(t)
    for xv in (xa, xb):
        v = pcbnew.PCB_VIA(b); v.SetPosition(P(xv, yv)); v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3))
        v.SetNet(nets['5V']); v.SetLocked(True); b.Add(v)

# ======== J3 FP008 (PicoBlade 8P vertical, f7: the plug goes in straight from the module's side) ========
# f12: the module's 8P socket is in the middle (x -7..7, y 0.4..4.4, its top 10.9 under the rim; user, 2026-11-26), not
# by the top wall as f6..f11 took it. J3 sits right of the middle over J1 (the top notch is at the left): its mated plug
# and the wires' bend (~7.5 under the board) clear the socket's top by 3.4. Turned 0: the pad row up, the MP pads down,
# pin 1 at -x. The footprint is KiCad's with the courtyard 0.1 round the copper and the body (vein_base.pretty, ..._Crt0.1).
J3 = load('vein_base.pretty', 'Molex_PicoBlade_53398-0871_1x08-1MP_P1.25mm_Vertical_Crt0.1', 'J3', 'FP008 (MX1.25 8P)',
          -1.7, 12.1, 0)                            # f13 (user's placement): the top middle
FP_PINS = ['5V', 'GND', 'FPTX', 'FPRX', 'IRQ', '3V3', 'FPDP', 'FPDM']    # the module's pins 1..8
wire(J3, {**{str(i + 1): n for i, n in enumerate(FP_PINS)}, 'MP': 'GND'})
C('C8', '10uF', '5V', 'GND', 9.3, 7.5, 90)             # the module's 200 mA, by J3 (f13: right of it)
for p in J3.Pads():                                 # every pad on the board (not in a window, off the edge) and clear
    bb_ = p.GetBoundingBox()                        # of the screw bosses
    for qx in (bb_.GetLeft(), bb_.GetRight()):
        for qy in (bb_.GetTop(), bb_.GetBottom()):
            x_, y_ = xy(pcbnew.VECTOR2I(qx, qy))
            assert inside(x_, y_, 0.5), ('J3 pad off the board', p.GetNumber(), x_, y_)
            assert hole_d(x_, y_) >= KEEP, ('J3 pad on a boss', p.GetNumber())
sig = sorted((xy(p.GetPosition())[0], int(p.GetNumber())) for p in J3.Pads() if p.GetNumber() != 'MP')
assert [n for _, n in sig] == list(range(1, 9)), 'J3 pin 1 is not at -x'

for i, ((a, c, y), (x, _)) in enumerate(zip(SLOTS, HOLES), 1):
    for xe in (a, c):                               # 3.0 inside the outline (the bracket over it, f8)
        assert inside(xe, y, 3.0), ('hole too near the edge', xe, y)
    h = load('MountingHole.pretty', 'MountingHole_2.2mm_M2', f'H{i}', 'M2', x, y)
    for p in h.Pads():                              # NPTH: the hole is the pad, round HOLE_D (f11)
        p.SetDrillSize(pcbnew.VECTOR2I(mm(HOLE_D), mm(HOLE_D))); p.SetSize(pcbnew.VECTOR2I(mm(HOLE_D), mm(HOLE_D)))
# f13: the 1/4"-20 mount hole (NPTH MOUNT_D) for the clip mount's stud, a nut on F
hm = load('MountingHole.pretty', 'MountingHole_6.5mm', 'H5', '1/4"', *MOUNT)
for p in hm.Pads():
    p.SetDrillSize(pcbnew.VECTOR2I(mm(MOUNT_D), mm(MOUNT_D))); p.SetSize(pcbnew.VECTOR2I(mm(MOUNT_D), mm(MOUNT_D)))


def box(bb_):
    return (pcbnew.ToMM(bb_.GetLeft()) - OX, OY - pcbnew.ToMM(bb_.GetBottom()),
            pcbnew.ToMM(bb_.GetRight()) - OX, OY - pcbnew.ToMM(bb_.GetTop()))


# ---- outline
def edge_loop(pts):
    for (a, c), (d, e) in zip(pts, pts[1:] + pts[:1]):
        sh = pcbnew.PCB_SHAPE(b); sh.SetShape(pcbnew.SHAPE_T_SEGMENT)
        sh.SetStart(P(a, c)); sh.SetEnd(P(d, e)); sh.SetLayer(pcbnew.Edge_Cuts); sh.SetWidth(mm(0.1)); b.Add(sh)


edge_loop(OUTLINE)
for fp in b.GetFootprints():                        # every part inside the outline (courtyard corners)
    cy_ = fp.GetCourtyard(pcbnew.F_CrtYd)
    if cy_.OutlineCount() and not fp.GetReference().startswith('H'):
        L, T_, Rr, B_ = box(cy_.BBox())
        where = set()
        for x_ in (L, Rr):
            for y_ in (T_, B_):
                if fp.GetReference() in ('J1', 'J2'):   # its front over the top edge (f13): check the rest
                    y_ = min(y_, YE - 0.3)
                if fp.IsFlipped():
                    assert inside(x_, y_, 0.2), (fp.GetReference(), x_, y_)
                    continue
                if in_poly(BODY, x_, y_):           # over the module: WALL off the body's outline (its wall)
                    assert edge_d(BODY, x_, y_) >= WALL, (fp.GetReference(), x_, y_, 'on the module\'s wall')
                    where.add('body')
                else:                               # f13: in the extension, off the module's outer face
                    assert edge_d(BODY, x_, y_) >= 0.3 and inside(x_, y_, 0.2), (fp.GetReference(), x_, y_)
                    where.add('ext')
        assert len(where) <= 1, (fp.GetReference(), 'across the module\'s wall')
        assert hole_d(L, T_, Rr, B_) >= KEEP, (fp.GetReference(), 'on a boss')   # the parts face the module
        assert mount_d(L, T_, Rr, B_) >= MOUNT_KEEP, (fp.GetReference(), 'by the mount hole')
for fp in b.GetFootprints():                        # every pad (F and B, the test pads too) KEEP from a hole's centre (f8)
    if fp.GetReference().startswith('H'):           # and MOUNT_KEEP from the mount hole's (f13)
        continue
    for p in fp.Pads():
        L, T_, Rr, B_ = box(p.GetBoundingBox())
        assert hole_d(L, T_, Rr, B_) >= KEEP, (fp.GetReference(), p.GetNumber())   # f15: R108 / L106 (the copied core) 3.89 / 3.96 off H4
        assert mount_d(L, T_, Rr, B_) >= MOUNT_KEEP, (fp.GetReference(), p.GetNumber(), 'by the mount hole')
for j in (J1, J2):                                  # f13: each USB-C's opening at the top edge (+y), its pads on the board
    L, T_, Rr, B_ = box(j.GetCourtyard(pcbnew.F_CrtYd).BBox())
    assert B_ > YE and T_ < YE, (j.GetReference(), 'opening not at the top edge')
    assert max(xy(q.GetPosition())[1] for q in j.Pads() if q.GetNumber()[:1] in 'AB') < YE - 2.0, 'pad row off the board'
    assert j.GetOrientationDegrees() % 360 == 180, (j.GetReference(), 'not turned to +y')
for fp in b.GetFootprints():                        # no bare copper on B under the module's bracket (f8): but the holes
    if fp.GetReference().startswith('H'):           # (f13: the bracket, 44 long and centred, ends at |y| BRACKET_Y)
        continue
    for p in fp.Pads():
        if p.IsOnLayer(pcbnew.B_Mask):
            L, T_, Rr, B_ = box(p.GetBoundingBox())
            if T_ > BRACKET_Y + BAND_CLR or B_ < -BRACKET_Y - BAND_CLR:
                continue
            assert all(Rr <= x0 - BAND_CLR or L >= x1 + BAND_CLR for x0, x1 in BRACKET), (fp.GetReference(), p.GetNumber(), 'under the bracket')


def text(s, x, y, layer=pcbnew.F_SilkS, size=1.0, rot=0):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(P(x, y)); t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(0.15)); t.SetTextAngleDegrees(rot)
    if layer == pcbnew.B_SilkS:
        t.SetMirrored(True)
    b.Add(t)


# silk: 1 character ~ 0.8 x size wide, centred: keep both ends inside the outline
# the outside is B (the parts face the module, f4): labels on B.SilkS, beside each USB-C on the board's inner side
SILK = [('PC', JX, 18.6, 1.0), ('DEVICE', -JX, 18.6, 1.0)]   # under each USB-C (f13: in the extension)
for t, x, y, sz in SILK:
    assert inside(x - len(t) * 0.4 * sz, y, 0.3) and inside(x + len(t) * 0.4 * sz, y, 0.3), t
    text(t, x, y, layer=pcbnew.B_SilkS, size=sz)
VERSION = open(os.path.join(HERE, '..', '..', 'VERSION')).read().strip()
LINES = [(f'FP008 USB {REV} v{VERSION}', 13.6, 0.8), ('CHECK CABLE PIN1=5V', 12.4, 0.8),
         ('J3 1:5V 2:G 3:TX 4:RX', 11.2, 0.8), ('5:IRQ 6:3V3 7:D+ 8:D-', 10.0, 0.8)]   # f12: the free top-right quarter
LX = 7.3                                            # their middle (f12's J1 x)
for t, y, sz in LINES:
    assert inside(LX - len(t) * 0.4 * sz, y, 0.3) and inside(LX + len(t) * 0.4 * sz, y, 0.3), t
    text(t, LX, y, layer=pcbnew.B_SilkS, size=sz)
for i, tps in enumerate(['BOOT', 'GND', 'RUN', 'DIO', 'CLK']):   # over each test pad on B (f12: a row)
    tx_, ty_ = TP_AT.get(TP[i][0], (TPX + TPP * i, TPY))
    text(tps, tx_, ty_ + 1.6, layer=pcbnew.B_SilkS, size=0.8)
    assert inside(tx_ - len(tps) * 0.32, ty_ + 1.6, 0.3) and inside(tx_ + len(tps) * 0.32, ty_ + 1.6, 0.3), tps

# f14: a pin-1 dot on F.SilkS by U6 (RP2354A) and Y106 (the crystal): the copied footprints have no silk, and JLC
# held SMT026112763287 (f13) to ask both parts' polarity (2026-11-28). Board offsets from pad 1 (y up), found by a
# search for the most room near pad 1: U6's at the chip's corner past pin 1 (left of the top row, above the left
# column; C113 is 0.1 off the corner straight out), Y106's above pad 1 (the crystal turned -90, pad 1 at the top left).
# The dot is part of the footprint; kept PIN1_CLR off every pad on F.
PIN1_DOT = {'U6': (-0.35, 0.65), 'Y106': (-0.2, 1.15)}
PIN1_R, PIN1_CLR = 0.2, 0.15
for ref_, (dx_, dy_) in PIN1_DOT.items():
    fp_ = next(f for f in b.GetFootprints() if f.GetReference() == ref_)
    p1 = next(p for p in fp_.Pads() if p.GetNumber() == '1')
    px_, py_ = xy(p1.GetPosition())
    cx_, cy_ = px_ + dx_, py_ + dy_
    g = pcbnew.FP_SHAPE(fp_); g.SetShape(pcbnew.SHAPE_T_CIRCLE); g.SetFilled(True); g.SetLayer(pcbnew.F_SilkS)
    g.SetWidth(mm(0.1)); g.SetStart(P(cx_, cy_)); g.SetEnd(P(cx_ + PIN1_R - 0.05, cy_)); g.SetLocalCoord(); fp_.Add(g)
    for f in b.GetFootprints():
        if f.IsFlipped():
            continue
        for p in f.Pads():
            L, T_, Rr, B_ = box(p.GetBoundingBox())
            d_ = math.hypot(max(L - cx_, 0, cx_ - Rr), max(T_ - cy_, 0, cy_ - B_))
            assert d_ >= PIN1_R + PIN1_CLR, (ref_, 'pin-1 dot on', f.GetReference(), p.GetNumber(), round(d_, 2))


def stitch(b, pitch=2.5, clr=0.25):
    """GND vias on a grid wherever nothing else is: they tie the F.Cu pour pieces between the tracks to B.Cu."""
    r = 0.3 + clr
    items = [t.GetEffectiveShape() for t in b.GetTracks()]
    items += [p.GetEffectiveShape() for fp in b.GetFootprints() for p in fp.Pads()]
    crt = [fp.GetCourtyard(pcbnew.F_CrtYd) for fp in b.GetFootprints()]
    n = 0
    y = Y0 + 1.5
    while y < YE - 1.0:
        x = X0 + 1.5
        while x < X1 - 1.0:
            q = P(x, y)
            ok = (inside(x, y, 1.0) and hole_d(x, y) > HOLE_CU + 0.3 and mount_d(x, y) > MOUNT_KEEP + 0.3
                  and not any(c.OutlineCount() and c.Contains(q) for c in crt)
                  and not any(s.Collide(q, mm(r)) for s in items))
            if ok:
                v = pcbnew.PCB_VIA(b); v.SetPosition(q); v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3))
                v.SetNet(nets['GND']); b.Add(v); items.append(v.GetEffectiveShape()); n += 1
            x += pitch
        y += pitch
    print(f'stitching vias: {n}')


def tie_islands(b, r=0.35, step=0.2):
    """Put a GND via into each filled pour piece (either layer) that has none, where both layers' fill has room for
    it, preferring spots outside the courtyards. Returns the number of vias added."""
    fills = {z.GetLayer(): z.GetFilledPolysList(z.GetLayer()) for z in b.Zones()     # the board-wide GND pours only
             if not z.GetIsRuleArea() and z.GetNetname() == 'GND' and z.GetAssignedPriority() == 0}
    gvias = [v.GetPosition() for v in b.GetTracks() if v.GetClass() == 'PCB_VIA' and v.GetNetname() == 'GND']
    crt = [fp.GetCourtyard(pcbnew.F_CrtYd) for fp in b.GetFootprints()]
    ring = [(mm(r * math.cos(a)), mm(r * math.sin(a))) for a in [k * math.pi / 4 for k in range(8)]]
    pth = [p.GetPosition() for f in b.GetFootprints() for p in f.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH]

    def room(poly, q):
        return poly.Contains(q) and all(poly.Contains(pcbnew.VECTOR2I(q.x + dx, q.y + dy)) for dx, dy in ring)

    added = 0
    for lay, fill in fills.items():
        other = [f for l, f in fills.items() if l != lay][0]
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
                    if (room(piece, q) and room(other, q) and hole_d(*xy(q)) > HOLE_CU + 0.35 and mount_d(*xy(q)) > MOUNT_KEEP + 0.3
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


# f8: hand routes after the .ses (the pins' escapes on the core's left side, measured: lanes 0.12 off the pads), and the
# rest of FPRX / FPTX / IRQ to J3 (grid A* over the board with the .ses in, written out as these points)
HAND = [
    ('FPTX', 'F', [(-24.15, 1.4), (-24.85, 1.4), (-25.2, 1.35)]),
    ('IRQ', 'F', [(-24.15, 1.0), (-24.6, 1.0), (-24.81, 0.79), (-26.5, 0.79), (-26.5, 1.3)]),
    ('FPRX', 'F', [(-24.15, 1.8), (-24.75, 1.8), (-24.825, 1.875), (-25.9, 1.875), (-25.9, 2.4)]),
    ('1V1', 'F', [(-24.15, 0.2), (-24.6, 0.2), (-24.67, 0.27), (-25.2, 0.27)]),      # pin 6 -> C108 (upside down)
    ('RXO2', 'F', [(-22.725, -9.5), (-22.725, -8.8)]),                                 # C104 -> the crystal's pad 3
]
# f10: H2's slot reaches x -20.7, and FPRX's run under it (y 10.25, IRQ 0.35 below and SDP under that) came 0.45 off it
# (the edge clearance is 0.5): FPRX now goes round the slot's left and top beside FPTX (FPTX outside, 0.35 apart), both
# redrawn by hand from (-23.275, 8.75) / (-25.2, 7.35): track centres >= 2.35 from the line the slot's centre runs on,
# <= 11.4 from the board's top-left corner's centre (R12: 0.5 edge clearance + half the track). IRQ as f9.
HAND_VIA = [('FPTX', -25.2, 1.35)]
# f13: freerouting left pin 6's 1V1 (its old way to the .ses's via left of C108 is gone) and U5's 5V; fixed in board
# coordinates (not moved with the core), added after the .ses (the .ses's own escapes end at these): pin 6 straight in to
# the copied 1V1 via under the chip, the via over U5's pin 5 up to J2's 5V tie on B (width, net, layer, points)
HAND_ABS = [(0.2, '1V1', 'F', [(13.25, 0.7), (14.55, 0.7)]),          # f15: (-1.0, -0.6) with the core
            (0.5, '5V', 'B', [(-15.5, 23.502), (-15.5, 24.725)]),
            (0.5, '5V', 'F', [(-15.5, 22.3375), (-15.5, 23.502)]),    # f15: U5's pin 5 up to the via (f13's .ses had it)
            # f15: R108's outer pad (USB D-) is boxed in under H4's ring: a via between them, freerouting takes D- on
            # from it. U6's pin 11 (3V3) to the 3V3 ring under the chip (its pour piece was cut off; from a grid A*,
            # 0.05 grid, clearance 0.13, written out as points)
            (0.2, 'SDN', 'F', [(16.5, 8.5), (16.6, 8.4), (16.6, 7.775)]),     # D-'s via (SDN_VIA) down to R108
            (0.2, '3V3', 'F', [(13.25, -1.3), (13.65, -1.3), (14.25, -1.9), (14.25, -2.35), (14.85, -2.95), (15.3, -2.95),
                               (15.5, -3.15), (15.5, -3.5375)]),
            # f15: after the .ses (grid A* on the routed board): J1's 5V (C8, the B track up to J1) to the left's (J3 pin 1)
            (0.5, '5V', 'F', [(-6.075, 13.35), (-7.2, 13.35), (-7.55, 13.7)]),
            (0.5, '5V', 'B', [(-7.55, 13.7), (-7.55, 16.45), (-7.7, 16.6), (-7.7, 17.15), (-7.3, 17.55)]),
            (0.5, '5V', 'F', [(-7.3, 17.55), (-7.15, 17.55), (-7.1, 17.6), (-0.15, 17.6), (2.05, 15.4), (10.8, 15.4),
                              (11.2111, 15.0)]),
            # SWDIO (pin 25) sits between SWCLK and RUN, whose escapes and the core's 0.6 1V1 track on B leave it no way
            # down: in under the chip to a via in the 3V3 ring (a ring: it stays joined round the other sides), on B
            # right of RUN and down beside it to TP4 (taken out of the row: there it is boxed in by SWCLK and RUN)
            (0.2, 'SWDIO', 'F', [(17.5, -3.55), (17.5, -2.8), (17.7, -2.55)]),
            # f15: on B freerouting takes it on from the via to TP4 (the column right of the core, TP_AT)
            ]
HAND_ABS_VIA = [('SWDIO', 17.7, -2.55), ('5V', -15.5, 23.502), ('SDN', 16.5, 8.5), ('5V', -7.55, 13.7), ('5V', -7.3, 17.55), ('5V', 11.2111, 15.0)]
# f12: J3 moved right of the middle; the hand routes from the escapes to J3 (f8..f11) are gone. The escapes go into the
# DSN as fixed wiring (locked, added in both runs: freerouting does not give fixed wiring back) and freerouting takes
# FPTX / IRQ / FPRX on from their ends.


HDX, HDY = RP[0] - RP0[0], RP[1] - RP0[1]          # f13: the escapes move with the core


def hand(b):
    for n, lay, pts in HAND:
        pts = [(x_ + HDX, y_ + HDY) for x_, y_ in pts]
        for (x0_, y0_), (x1_, y1_) in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b); t.SetStart(P(x0_, y0_)); t.SetEnd(P(x1_, y1_)); t.SetWidth(mm(0.2))
            t.SetLayer(pcbnew.F_Cu if lay == 'F' else pcbnew.B_Cu); t.SetNet(nets[n]); t.SetLocked(True); b.Add(t)
    for w_, n, lay, pts in HAND_ABS:
        for (x0_, y0_), (x1_, y1_) in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b); t.SetStart(P(x0_, y0_)); t.SetEnd(P(x1_, y1_)); t.SetWidth(mm(w_))
            t.SetLayer(pcbnew.F_Cu if lay == 'F' else pcbnew.B_Cu); t.SetNet(nets[n]); t.SetLocked(True); b.Add(t)
    for n, x_, y_ in HAND_ABS_VIA:
        v = pcbnew.PCB_VIA(b); v.SetPosition(P(x_, y_)); v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3))
        v.SetNet(nets[n]); v.SetLocked(True); b.Add(v)
    for n, x_, y_ in HAND_VIA:
        v = pcbnew.PCB_VIA(b); v.SetPosition(P(x_ + HDX, y_ + HDY)); v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3))
        v.SetNet(nets[n]); v.SetLocked(True); b.Add(v)


hand(b)
os.chdir(HERE)
# f13: no copper (tracks, vias, pour) within MOUNT_KEEP of the mount hole, both layers; f15 (2026-12-05, user on f13's
# real board: tracks ran 0.4 off H2's / H3's edge, the pour 0.25 off every hole's): none within HOLE_CU of H1..H4 either
for cx_, cy_, r_ in [(*MOUNT, MOUNT_KEEP)] + [(x_, y_, HOLE_CU) for x_, y_ in HOLES]:
    for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
        k = pcbnew.ZONE(b); k.SetIsRuleArea(True); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True)
        k.SetDoNotAllowCopperPour(True); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
        k.SetLayer(lay); ko = k.Outline(); ko.NewOutline()
        for i in range(48):
            t = 2 * math.pi * i / 48
            q_ = P(cx_ + r_ / math.cos(math.pi / 48) * math.cos(t), cy_ + r_ / math.cos(math.pi / 48) * math.sin(t))
            ko.Append(q_.x, q_.y)
        b.Add(k)
if 'dsn' in sys.argv[1:]:
    core.keepouts()
else:
    core.zones()
if 'dsn' in sys.argv[1:]:
    b.Save(f'{NAME}.kicad_pcb')
    b = pcbnew.LoadBoard(f'{NAME}.kicad_pcb')
    print('dsn', pcbnew.ExportSpecctraDSN(b, f'{NAME}.dsn'))
    # 5V routed 0.5 wide (the FP008's 200 mA), 3V3 0.3 (0.3 still meets the RP2354A's 0.4 pitch pins with 0.12
    # clearance; the core's 3V3 is ~50 mA): net classes written into the DSN for freerouting
    d = open(f'{NAME}.dsn').read()
    i = d.index('    (class kicad_default'); j = d.index('(circuit', i)
    body = d[i:j]
    for n in ('5V', '3V3'):
        body = re.sub(rf'(?<=\s){n}(?=\s)', '', body)
    d = (d[:i] + '    (class PWR 5V\n      (circuit (use_via Via[0-1]_600:300_um))\n'
         '      (rule (width 500) (clearance 150))\n    )\n'
         '    (class P3V3 3V3\n      (circuit (use_via Via[0-1]_600:300_um))\n'
         '      (rule (width 300) (clearance 120))\n    )\n' + body + d[j:])
    open(f'{NAME}.dsn', 'w').write(d)
else:
    if os.path.exists(f'{NAME}.ses'):
        import_ses(b, nets, f'{NAME}.ses')
        # f8..f11 took the .ses's GND / 3V3 / 1V1 tracks round the core's left pins out here and routed FPRX / FPTX / IRQ
        # by hand; f12: the pins' escapes (HAND) go into the DSN as fixed wiring and freerouting does the rest, so the
        # .ses is taken as it is
        print('pruned dangling', prune_dangling(b, [t for t in b.GetTracks() if t.GetClass() != 'PCB_VIA' and not t.IsLocked()]))
    stitch(b)
    b.Save(f'{NAME}.kicad_pcb')
    # GND pour on both layers, filled on a reloaded board; pieces with no way to GND are dropped
    b = pcbnew.LoadBoard(f'{NAME}.kicad_pcb')
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(b.FindNet('GND'))
        ol = z.Outline(); ol.NewOutline()
        for x, y in OUTLINE:
            ol.Append(mm(OX + x), mm(OY - y))
        z.SetLocalClearance(mm(0.25)); z.SetMinThickness(mm(0.25)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)    # islands get a via first (below)
        b.Add(z)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    for _ in range(3):                                   # tie every pour piece left without a via to the other layer
        if not tie_islands(b):
            break
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    for z in b.Zones():                                  # then drop what is still floating
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    # a stitching via left in no pour on one layer does nothing
    fills = [z.GetFilledPolysList(z.GetLayer()) for z in b.Zones() if z.GetNetname() == 'GND' and z.GetAssignedPriority() == 0]
    loose = [v for v in b.GetTracks() if v.GetClass() == 'PCB_VIA' and v.GetNetname() == 'GND'
             and not all(f.Contains(v.GetPosition()) for f in fills)
             and not any(t.GetClass() != 'PCB_VIA' and t.GetNetname() == 'GND' and t.HitTest(v.GetPosition())
                         for t in b.GetTracks())]
    for v in loose:
        b.Remove(v)
    print(f'removed {len(loose)} loose vias')
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    # a via joining two pour pieces that hold no GND pad or track end only ties floating copper together: drop it
    # (its pieces then go as islands)
    def anchored(poly, i):
        piece = pcbnew.SHAPE_POLY_SET(); piece.AddOutline(poly.Outline(i))
        for h in range(poly.HoleCount(i)):
            piece.AddHole(poly.Hole(i, h))
        pads = [p_.GetPosition() for fp in b.GetFootprints() for p_ in fp.Pads() if p_.GetNetname() == 'GND']
        ends = [q for t in b.GetTracks() if t.GetClass() != 'PCB_VIA' and t.GetNetname() == 'GND'
                for q in (t.GetStart(), t.GetEnd())]
        return any(piece.Contains(q) for q in pads + ends)
    for _ in range(3):
        fl = {z.GetLayer(): z.GetFilledPolysList(z.GetLayer()) for z in b.Zones()
              if z.GetNetname() == 'GND' and z.GetAssignedPriority() == 0}
        idle = []
        for v in [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA' and t.GetNetname() == 'GND']:
            q = v.GetPosition()
            ok = False
            for f in fl.values():
                for i in range(f.OutlineCount()):
                    pc = pcbnew.SHAPE_POLY_SET(); pc.AddOutline(f.Outline(i))
                    if pc.Contains(q) and anchored(f, i):
                        ok = True
            if not ok and not any(t.GetClass() != 'PCB_VIA' and t.GetNetname() == 'GND' and t.HitTest(q)
                                  for t in b.GetTracks()):
                idle.append(v)
        for v in idle:
            b.Remove(v)
        print(f'removed {len(idle)} vias between floating pieces')
        if not idle:
            break
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    for t in b.GetTracks():                              # f13: no track / via within MOUNT_KEEP of the mount hole
        (x0_, y0_), (x1_, y1_) = xy(t.GetStart()), xy(t.GetEnd())
        dx_, dy_ = x1_ - x0_, y1_ - y0_
        u = max(0.0, min(1.0, ((MOUNT[0] - x0_) * dx_ + (MOUNT[1] - y0_) * dy_) / (dx_ * dx_ + dy_ * dy_ or 1)))
        d_ = math.hypot(x0_ + u * dx_ - MOUNT[0], y0_ + u * dy_ - MOUNT[1]) - pcbnew.ToMM(t.GetWidth()) / 2
        assert d_ >= MOUNT_KEEP - 0.01, (t.GetNetname(), t.GetClass(), (x0_, y0_), (x1_, y1_), round(d_, 3), 'by the mount hole')
        for hx_, hy_ in HOLES:                           # f15: nor within HOLE_CU of a screw hole
            u = max(0.0, min(1.0, ((hx_ - x0_) * dx_ + (hy_ - y0_) * dy_) / (dx_ * dx_ + dy_ * dy_ or 1)))
            d_ = math.hypot(x0_ + u * dx_ - hx_, y0_ + u * dy_ - hy_) - pcbnew.ToMM(t.GetWidth()) / 2
            assert d_ >= HOLE_CU - 0.01, (t.GetNetname(), t.GetClass(), (x0_, y0_), (x1_, y1_), round(d_, 3), 'by a screw hole')
    for z in b.Zones():                                  # nor pour
        if not z.GetIsRuleArea():
            f = z.GetFilledPolysList(z.GetLayer())
            for i in range(f.OutlineCount()):
                for k in range(f.Outline(i).PointCount()):
                    q = f.Outline(i).CPoint(k)
                    assert mount_d(*xy(pcbnew.VECTOR2I(q.x, q.y))) >= MOUNT_KEEP - 0.01, ('pour by the mount hole', z.GetNetname())
                    assert hole_d(*xy(pcbnew.VECTOR2I(q.x, q.y))) >= HOLE_CU - 0.01, ('pour by a screw hole', z.GetNetname())
    b.Save(f'{NAME}.kicad_pcb')
LIBS['MountingHole'] = FP + 'MountingHole.pretty'
with open('fp-lib-table', 'w') as f:
    f.write('(fp_lib_table\n  (version 7)\n')
    for nick, uri in sorted(LIBS.items()):
        f.write(f'  (lib (name "{nick}")(type "KiCad")(uri "{uri}")(options "")(descr ""))\n')
    f.write(')\n')
for fp in b.GetFootprints():
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    bb = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False, False)
    print(f'{fp.GetReference():4s}', xy(fp.GetPosition()), 'crtyd x', round(pcbnew.ToMM(bb.GetLeft()) - OX, 2),
          round(pcbnew.ToMM(bb.GetRight()) - OX, 2), 'y', round(OY - pcbnew.ToMM(bb.GetBottom()), 2),
          round(OY - pcbnew.ToMM(bb.GetTop()), 2))
print('saved')
