"""Cut low-res, game-style textures out of the user's reference sheet.
Usage: python textures.py   (needs numpy, scipy, pillow)"""
import os
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt
from landmarks import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = np.asarray(Image.open(f'{ROOT}/ref/cat_reference.png').convert('RGB')).astype(float)


def sample(x, y):
    """Bilinear lookup in the reference sheet."""
    x = np.clip(x, 0, REF.shape[1] - 1.001); y = np.clip(y, 0, REF.shape[0] - 1.001)
    x0, y0 = x.astype(int), y.astype(int); fx, fy = (x - x0)[..., None], (y - y0)[..., None]
    return (REF[y0, x0] * (1 - fx) + REF[y0, x0 + 1] * fx) * (1 - fy) + (REF[y0 + 1, x0] * (1 - fx) + REF[y0 + 1, x0 + 1] * fx) * fy


def save(name, a, size=None, levels=40):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if size:
        im = im.resize(size, Image.BOX)
    b = np.asarray(im).astype(float)
    b = np.round(b / 255 * levels) / levels * 255          # limited palette, game-texture feel
    Image.fromarray(b.astype(np.uint8)).save(f'{ROOT}/textures/{name}.png')


def fill_outside(img, mask):
    """Replace studio background by the nearest fur pixel so silhouettes never show a dark fringe."""
    i = distance_transform_edt(~mask, return_distances=False, return_indices=True)
    return img[i[0], i[1]]


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def poly_mask(box, polys):
    im = Image.new('L', (box[2] - box[0], box[3] - box[1])); d = ImageDraw.Draw(im)
    for p in polys:
        d.polygon([(x - box[0], y - box[1]) for x, y in p], fill=255)
    return np.asarray(im) > 0


# ---- face, front projection: box covers x 980..1244, y 0..276
box = (980, 0, 1244, 276)
shrink = 0.955
half = [(dx * shrink, dz * shrink) for dx, dz in OUTLINE]
ear = [(dx * 0.985, dz) for dx, dz in EAR]
polys = [[(FX + s * dx, FY - dz) for s, h in ((1, half), (-1, half[::-1])) for dx, dz in h]]
for s in (1, -1):
    cx, cz = np.mean(ear, 0)
    polys.append([(FX + s * (cx + (dx - cx) * 0.9), FY - (cz + (dz - cz) * 0.93)) for dx, dz in ear])
face = REF[box[1]:box[3], box[0]:box[2]]
save('face_front', fill_outside(face, poly_mask(box, polys)), (176, 184), levels=48)

# ---- profile projection: box 975..1244 x 460..637
box = (975, 460, 1244, 637)
prof = [(1019, 578), (1040, 556), (1052, 530), (1066, 518), (1085, 508), (1112, 502), (1132, 466), (1140, 464), (1150, 482), (1160, 505), (1172, 520),
        (1188, 545), (1200, 575), (1212, 610), (1214, 636), (1100, 636), (1065, 630), (1040, 620), (1024, 600)]
save('face_side', fill_outside(REF[box[1]:box[3], box[0]:box[2]], poly_mask(box, [prof])), (180, 118), levels=48)

# ---- back of the head: 585..701 x 20..150
box = (585, 20, 701, 150)
bk = [(598, 30), (608, 34), (624, 50), (662, 50), (676, 34), (688, 30), (690, 60), (688, 100), (690, 150), (596, 150), (598, 100), (597, 60)]
save('face_back', fill_outside(REF[box[1]:box[3], box[0]:box[2]], poly_mask(box, [bk])), (77, 87))

# ---- torso wrap: u = angle (0.5 = belly/chest, 0/1 = spine), v = neck (0) -> rump (1)
H, W = 256, 256
v, u = np.mgrid[0:H, 0:W] / [[[H]], [[W]]]
th = (u - 0.5) * 2 * np.pi                                       # 0 = front, +-pi = back
yb = 138 + v * 262
hwb = np.interp(yb, [138, 160, 200, 250, 300, 350, 400], [40, 46, 54, 66, 78, 80, 74])
back = sample(np.interp(yb, [138, 170, 230], [645, 647, 652]) + np.sin(th) * hwb * 0.90, yb)
tri = 1 - np.abs(((v - 0.42) / 0.29) % 2 - 1)                   # below the forelegs the sheet hides the belly: mirror the chest fur
yf = np.where(v < 0.42, 150 + v / 0.42 * 102, 204 + tri * 48)
front = sample(144 + np.sin(th) * 37, yf)
belly = smooth(0.35, 0.6, v)[..., None] * 0.30
front = front * (1 - belly) + np.array([196, 168, 132.]) * belly  # warm lighter belly like the sheet's chest swatch
w = np.maximum(smooth(0.95, 1.6, np.abs(th)), smooth(0.86, 1.0, v) * smooth(0.4, 0.9, np.abs(th)))[..., None]
save('torso', front * (1 - w) + back * w, (176, 176))

# ---- foreleg wrap (striped leg + paw of the sitting pose): v = shoulder (0) -> toes (1)
v, u = np.mgrid[0:256, 0:96] / [[[256]], [[96]]]
th = (u - 0.5) * 2 * np.pi
y = 262 + v * 174
xc = np.interp(y, [262, 300, 340, 380, 408, 425, 437], [118, 120, 123, 125, 125, 125.5, 125.5])
hw = np.interp(y, [262, 300, 340, 380, 408, 425, 437], [15, 16, 15.5, 14, 13.5, 16.5, 15])
leg = sample(xc + np.sin(th) * hw, y)
save('foreleg', leg, (56, 150))
# ---- hind leg wrap: flank fur on the haunch blending into the striped lower leg
flank = sample(470 + np.sin(th) * 34, 290 + v * 240)
w = smooth(0.30, 0.52, v)[..., None]
low = sample(np.interp(v, [0.4, 1], [122, 125]) + np.sin(th) * 13.5, np.interp(v, [0.4, 1.0], [316, 408]))
inner = ((1 - smooth(0.5, 1.5, np.abs(th))) * 0.75)[..., None]
flank = flank * (1 - inner) + (sample(144 + np.sin(th) * 30, 206 + v * 120) * 0.8 + np.array([196, 168, 132.]) * 0.2) * inner   # tan inner thigh, no hard edge against the belly
save('hindleg', flank * (1 - w) + low * w, (56, 150))
# ---- hind foot: v = ankle (0) -> toes (1), u = 0.5 on top
y = 388 + v * 49
save('foot', sample(125 + np.sin(th) * np.interp(y, [388, 410, 425, 437], [13, 13.5, 16.5, 15]), y), (48, 48))
# ---- tail: sheet fur with the dark rings and black tip of the reference
fur = sample(1000 + (u * 2 % 1) * 60, 690 + (v * 240) % 110)
rings = 0.5 + 0.5 * np.sin(v * 2 * np.pi * 7.5 + 0.8)
dark = (smooth(0.45, 0.75, rings) * (0.35 + 0.55 * v))
dark = np.maximum(dark, smooth(0.80, 0.90, v) * 0.92)[..., None]
save('tail', fur * (1 - dark) + np.array([26, 22, 20.]) * dark, (32, 128))
names = ['face_front', 'face_side', 'face_back', 'torso', 'foreleg', 'hindleg', 'foot', 'tail']
if __name__ == '__main__':
    x = 0; sheet = Image.new('RGB', (1900, 560))
    for n in names:
        im = Image.open(f'{ROOT}/textures/{n}.png'); im = im.resize((im.width * 3 // (1 if im.width < 100 else 2), im.height * 3 // (1 if im.width < 100 else 2)), Image.NEAREST)
        sheet.paste(im, (x, 0)); x += im.width + 8
    sheet.save(f'{ROOT}/textures/_sheet.png')
