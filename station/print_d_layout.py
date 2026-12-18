"""Print D's layout: the numbers its case (station/build_station_print.py concept_d()) and its board
(pcb/station_board/build_board_d.py -> station_board_print_d) share. Plain Python (no CadQuery, no KiCad): both import it.

Coordinates: the case's = the board's, mm. x left -> right, y front (-y, the C6's antenna, J6's opening) -> back
(+y, the USB-C), the inside of the walls' front face at y 0. The DB9's mating face is +x.
"""

# the walls' inside
XI0, XI1 = -17.5, 17.5
YI0 = 0.0
# J6 (HY2.0 Grove, opening -y) right of the C6. Its body's front 2.8 behind the front wall's inside: its fitting
# nails' pads (MP, 5.3 either side, 3.6 long from 0.3 behind the front) keep the copper-to-edge 0.5 off the board's
# notch round the lid's front-+x corner column, and its courtyard just clears the C6's (the C6 cannot go further left:
# its pads 0.5 off the board's -x edge)
GX = 9.05
GF = 2.8                                   # its body's front
GY = GF + 5.4                              # its footprint's origin (the body's front 5.4 before it)
HY20_DEPTH, J6_DB9_B = 9.25, 2.6
DB9_HALF_W = 15.4                          # the DB9's flange's half length taken for the layout (shapes' 15.425)
DY = GF + HY20_DEPTH + J6_DB9_B + DB9_HALF_W   # the DB9's middle
USBC_L = 7.35
YI1 = DY + DB9_HALF_W + USBC_L + 1.0       # the back: the USB-C behind the DB9's end on -x of it
# the board: inside the walls, its +x edge at the DB9's flange (the shell out through the +x wall), corners chamfered
BX0, BX1 = XI0 + 0.2, XI1 - 0.05
BY0, BY1 = YI0 + 0.2, YI1 - 0.2
BOARD_CH = 1.0
# U6 ESP32-C6-WROOM-1 (18 x 25.5) turned 180: its antenna to the front, its pads 0.5 off the board's -x edge
C6_W, C6_L, C6_PAD, C6_ANT = 18.0, 25.5, 0.5, 6.0
C6_X0 = BX0 + 0.5 + C6_PAD                 # the module's -x side
C6_Y0 = YI0 + 0.5                          # its antenna end
UX, UY = C6_X0 + C6_W / 2, C6_Y0 + 15.745  # the footprint's origin (the pad rows' middle; 15.745 to the antenna end)
# behind the C6: U1 SP3232E (TSSOP-16 along y; MAX3232's pinout), its pump caps C1..C4 behind it, C5 at its VCC
U1_XY = (-9.1, 32.3)
# J1 USB-C (HRO TYPE-C-31-M-12, turned 180: opening +y), its front 0.1 inside the back wall
USB_X = C6_X0 + 8.5
USB_FRONT = YI1 - 0.1
USB_Y = USB_FRONT - 3.65                   # the footprint's origin (its body 3.65 before it)
# R8 / R9: 0 ohm for print_b's SW1 at 1+2 (passthrough; v0.89, the switch was an Extended part) behind the DB9
R8_XY = (7.0, YI1 - 4.0)
R9_XY = (7.0, YI1 - 6.0)
# U3 LDO between the USB-C and SW1
U3_XY = (0.6, YI1 - 3.2)
# the board's two M2 self-tapping screws into the floor's bosses (the front half has no room clear of the parts)
HOLES = [(XI0 + 2.8, 40.5), (C6_X0 + C6_W - 1.0, 40.5)]
# the lid: M2 x 5 countersunk self-tapping screws into ledges on the walls (shapes.ledges() picks them clear of every
# part in xy; concept_d asserts these), and a pan head into the column in the front-+x corner (J6 under it)
LEDGE_D, LEDGE_W = 3.9, 6.0                # (station/shapes.py)
LID_LEDGES = [(-15.6, 29.7), (-15.6, YI1 - 4.6), (13.2, YI1 - 1.9)]   # (v0.89: the back-right one on the back wall)
CORNER = (XI1 - 0.7, YI0 + 0.6)            # the column's screw
CORNER_NOTCH = 2.0                         # the board's notch round it (the column 1.8)


def ledge_notch(x, y):
    """The board's notch (x0, x1, y0, y1) under a ledge: the ledge + 0.3, out past the board's edge under it; run out
    past the next edge too when it would leave a sliver under 2.0 there."""
    if abs(x - XI0) < 3 or abs(x - XI1) < 3:          # on the -x / +x wall
        x0, x1 = (XI0 - 1, XI0 + LEDGE_D + 0.3) if x < 0 else (XI1 - LEDGE_D - 0.3, XI1 + 1)
        y0, y1 = y - LEDGE_W / 2 - 0.3, y + LEDGE_W / 2 + 0.3
        if BY1 - y1 < 2.0:
            y1 = YI1 + 1
    else:                                             # on the back wall
        x0, x1 = x - LEDGE_W / 2 - 0.3, x + LEDGE_W / 2 + 0.3
        y0, y1 = YI1 - LEDGE_D - 0.3, YI1 + 1
        if BX1 - x1 < 2.0:
            x1 = XI1 + 1
        if x0 - BX0 < 2.0:
            x0 = XI0 - 1
    return x0, x1, y0, y1
