"""Measurements taken from ref/cat_reference.png (pixels). Shared by textures.py and cat.py."""
# --- front face photo: centre line x, nose-tip y, pixels per model unit
FX, FY, FS = 1111.0, 172.0, 933.0
# head outline without ears, right half, (dx, dz) px from nose tip, top -> chin
OUTLINE = [(0, 120), (24, 121), (46, 118), (70, 103), (87, 84), (95, 62), (97, 38), (94, 8), (84, -22), (62, -48), (34, -62), (0, -66)]
# ear (right half): inner base, inner-edge mid, tip, outer-edge mid, outer base
EAR = [(40, 114), (68, 143), (101, 169), (101, 122), (98, 78)]
# --- back view (panel 3): centre x, crown y, px per unit for the head
BX, BY, BS = 643.0, 47.0, 438.0
# --- profile photo -> (depth behind nose tip, height above nose tip) in model units
PROFILE = [((1019, 581), (0.0, 0.0)), ((1078, 552), (0.066, 0.050)), ((1060, 630), (0.040, -0.069)),
           ((1062, 520), (0.058, 0.086)), ((1138, 463), (0.135, 0.178)), ((1163, 535), (0.150, 0.085)), ((1110, 503), (0.105, 0.128))]
