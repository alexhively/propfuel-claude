#!/usr/bin/env python3
"""TOON 10s test: Ben Franklin starts the Junto, Philadelphia 1727. Captions only, no voice.
Python writes SVG -> rsvg-convert rasterises at 2x -> Pillow/numpy composite + old-cartoon finish -> ffmpeg."""
import math, random, subprocess, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, N, S = 1080, 1920, 30, 300, 2
PAD = 150  # world canvas is -150..1230 x -150..2070, so the camera can move without showing an edge
ROOT = os.path.dirname(os.path.abspath(__file__))
LD = os.path.join(ROOT, 'layers'); os.makedirs(LD, exist_ok=True)

INK, FINE = '#170b08', '#4d140a'
# locked palette: cobalt, salmon skin, cream, gold, red (+ one shade / one light each)
C = dict(blue='#2d4a9e', blue_d='#1c2f6e', skin='#ee8a6c', skin_d='#c55f4b', skin_l='#f9b49b',
         cream='#f2e4c2', cream_d='#cdb48e', gold='#d9a23b', gold_d='#9f6f27', red='#a8342a', red_d='#72211b',
         lilac='#e4d8ef', mouth='#2a0e0a')

# ---------------- ink kit ----------------
R = random.Random
def catmull(p, n=8, closed=False):
    p = list(p)
    p = [p[-1]] + p + [p[0], p[1]] if closed else [p[0]] + p + [p[-1]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed: out.append(p[-2])
    return out

def pathd(poly): return 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in poly) + ' Z'

def ink(pts, w=4.0, seed=0, color=INK, op=1.0, taper=True):
    """Point list -> filled variable-width polygon: pressure swell, tapered ends, slight wobble. Never SVG stroke."""
    r = R(seed); c = catmull(pts, 8)
    L = [0.0]
    for a, b in zip(c, c[1:]): L.append(L[-1] + math.dist(a, b))
    tot = L[-1] or 1; ph = r.random() * 6
    left, right = [], []
    for i, (x, y) in enumerate(c):
        a, b = c[max(i - 1, 0)], c[min(i + 1, len(c) - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d; t = L[i] / tot
        pr = (math.sin(math.pi * t) ** 0.55 if taper else 1) * (0.8 + 0.3 * math.sin(ph + t * 7))
        hw = max(0.12, w * pr / 2); wob = 0.7 * math.sin(ph * 2 + L[i] * 0.05)
        x += nx * wob; y += ny * wob
        left.append((x + nx * hw, y + ny * hw)); right.append((x - nx * hw, y - ny * hw))
    return f'<path d="{pathd(left + right[::-1])}" fill="{color}" opacity="{op}"/>'

def jit(p, seed, a=1.6):
    r = R(seed); return [(x + r.uniform(-a, a), y + r.uniform(-a, a)) for x, y in p]

def outline(ctrl, w, seed, parts=3, color=INK):
    """Closed outline as a few overlapping tapered strokes, like a pen lifted between passes."""
    n = len(ctrl); r = R(seed); st = r.randrange(n); seg = max(2, n // parts); s = ''
    for k in range(parts):
        pts = [ctrl[(st + k * seg + i) % n] for i in range(-1, seg + 2)]
        s += ink(pts, w, seed * 7 + k, color)
    return s

CID = [0]
def nid(): CID[0] += 1; return f'k{CID[0]}'

def shape(ctrl, fill, seed, shade=None, w=4.0, cut=0.12, line=True, light=None):
    """Flat fill + hard diagonal shadow (light from upper-left) + ink outline."""
    ctrl = jit(ctrl, seed); sm = catmull(ctrl, 8, closed=True); d = pathd(sm)
    s = f'<path d="{d}" fill="{fill}"/>'
    if shade or light:
        xs = [p[0] for p in sm]; ys = [p[1] for p in sm]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2; Rr = max(max(xs) - min(xs), max(ys) - min(ys))
        cid = nid(); s += f'<clipPath id="{cid}"><path d="{d}"/></clipPath>'
        if shade:
            ox = cx + cut * Rr
            pts = [(ox + .55 * Rr, cy - 1.5 * Rr), (cx + 3 * Rr, cy - 1.5 * Rr), (cx + 3 * Rr, cy + 1.5 * Rr), (ox - .55 * Rr, cy + 1.5 * Rr)]
            s += f'<polygon clip-path="url(#{cid})" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{shade}"/>'
        if light:  # small lit patch upper-left where bone/fat catches light
            lx, ly, lrx, lry = light
            s += f'<g clip-path="url(#{cid})">' + shape(blobpts(lx, ly, lrx, lry, seed + 5, 10, .12), C_light_for(fill), seed + 9, line=False) + '</g>'
    if line: s += outline(ctrl, w, seed)
    return s

def C_light_for(fill): return {C['skin']: C['skin_l'], C['cream']: '#fbf3dc', C['gold']: '#efc463'}.get(fill, fill)

def blobpts(cx, cy, rx, ry, seed, n=14, lump=.08):
    r = R(seed); return [(cx + math.cos(2 * math.pi * i / n) * rx * (1 + r.uniform(-lump, lump)),
                          cy + math.sin(2 * math.pi * i / n) * ry * (1 + r.uniform(-lump, lump))) for i in range(n)]

def ticks(cx, cy, rx, ry, n, seed, ln=8, w=2.2, color=FINE, ang=None, op=.8):
    r = R(seed); s = ''
    for i in range(n):
        a = r.random() * 2 * math.pi; dd = math.sqrt(r.random())
        x, y = cx + math.cos(a) * rx * dd, cy + math.sin(a) * ry * dd
        th = (ang if ang is not None else r.uniform(0, math.pi)) + r.uniform(-.35, .35); l = ln * r.uniform(.6, 1.2)
        s += ink([(x, y), (x + math.cos(th) * l, y + math.sin(th) * l)], w, seed * 131 + i, color, op)
    return s

def dashrows(x0, y0, x1, y1, rows, per, seed, ln=10, w=2, color=FINE, op=.55, slope=0.0):
    r = R(seed); s = ''
    for i in range(rows):
        y = y0 + (y1 - y0) * (i + .5) / rows
        for j in range(per):
            x = x0 + (x1 - x0) * (j + r.uniform(.2, .8)) / per; yy = y + r.uniform(-2, 2)
            s += ink([(x, yy), (x + ln, yy + slope * ln + r.uniform(-1.5, 1.5))], w, seed * 997 + i * 50 + j, color, op)
    return s

def sparkle(x, y, r, color='#fff6dc'):
    pts = []
    for i in range(8):
        a = i * math.pi / 4; rr = r if i % 2 == 0 else r * .22
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    return f'<polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="{color}"/>'

def circle_ink(cx, cy, r, w, seed, color):
    pts = [(cx + math.cos(a) * r, cy + math.sin(a) * r) for a in np.linspace(-.3, 2 * math.pi + .25, 14)]
    return ink(pts, w, seed, color)

# ---------------- cast: Ben Franklin, 21 (caricature: huge lumpy head, long pale hair, round specs) ----------------
HEAD = [(540, 445), (628, 455), (705, 505), (742, 590), (752, 690), (768, 790), (782, 880), (750, 958), (668, 1006),
        (560, 1026), (452, 1008), (350, 960), (310, 880), (326, 790), (338, 690), (350, 590), (382, 505), (455, 455)]
EYES = [(486, 716), (598, 712)]

def eye(ex, ey, seed, cover, look=3, closed=False):
    rx, ry = 25, 14; s = ''
    if closed:
        s += ink([(ex - rx - 4, ey - 2), (ex, ey + 5), (ex + rx + 4, ey - 2)], 6, seed)
    else:
        cid = nid(); el = f'<ellipse cx="{ex}" cy="{ey}" rx="{rx}" ry="{ry}"'
        s += f'<clipPath id="{cid}">{el}/></clipPath>{el} fill="{C["lilac"]}"/>'
        s += f'<g clip-path="url(#{cid})"><circle cx="{ex + look}" cy="{ey + 2}" r="7.5" fill="{INK}"/>'
        s += f'<circle cx="{ex + look - 2.5}" cy="{ey - .5}" r="2" fill="{C["cream"]}"/>'
        ly = ey - ry + cover * 2 * ry
        s += f'<rect x="{ex - rx - 2}" y="{ey - ry - 3}" width="{2 * rx + 4}" height="{ly - ey + ry + 3}" fill="{C["skin"]}"/></g>'
        s += ink([(ex - rx - 5, ly + 3), (ex - rx * .3, ly - 1), (ex + rx * .4, ly - 1), (ex + rx + 5, ly + 4)], 6.5, seed)  # thick lash line
        s += ink([(ex - rx + 2, ey + ry - 1), (ex, ey + ry + 2), (ex + rx - 2, ey + ry - 1)], 2.4, seed + 1, FINE, .85)
    s += ink([(ex - rx - 2, ey - ry - 8), (ex, ey - ry - 13), (ex + rx + 2, ey - ry - 8)], 2.6, seed + 2, FINE, .9)  # lid crease
    for k, dy in enumerate((ry + 12, ry + 22)):  # stacked bags
        s += ink([(ex - rx + 4 + k * 3, ey + dy - 4), (ex, ey + dy + 1), (ex + rx - 2 - k * 3, ey + dy - 5)], 2.4, seed + 3 + k, FINE, .8)
    return s

def brow(x0, x1, y, seed, lift=0, tilt=0):
    pts = [(x0, y + 10 - lift + tilt), (x0 + 25, y - 6 - lift), ((x0 + x1) / 2 + 10, y - 9 - lift), (x1, y + 2 - lift - tilt),
           (x1 - 4, y + 12 - lift - tilt), ((x0 + x1) / 2, y + 5 - lift), (x0 + 12, y + 14 - lift + tilt)]
    return shape(pts, C['cream'], seed, w=3.2) + ticks((x0 + x1) / 2, y + 2 - lift, (x1 - x0) / 2.4, 6, 9, seed, 9, 1.8, INK, 0, .7)

def spectacles(seed):
    s = ''
    for i, (ex, ey) in enumerate(EYES):
        s += circle_ink(ex, ey + 2, 37, 4, seed + i, C['gold_d'])
    s += ink([(523, 712), (542, 703), (561, 708)], 3.5, seed + 5, C['gold_d'])
    s += ink([(449, 708), (380, 690), (352, 682)], 3.2, seed + 6, C['gold_d'])
    s += ink([(635, 705), (700, 688), (735, 680)], 3.2, seed + 7, C['gold_d'])
    s += sparkle(470, 696, 11)
    return s

def nose(seed):
    pts = [(531, 728), (553, 728), (562, 782), (588, 818), (585, 852), (556, 866), (541, 858), (515, 864), (494, 850), (499, 815), (524, 782)]
    s = shape(pts, C['skin'], seed, C['skin_d'], 3.8, cut=.05, light=(525, 832, 16, 12))
    s += ink([(512, 852), (522, 846), (530, 853)], 4, seed + 3) + ink([(556, 853), (565, 846), (575, 852)], 4, seed + 4)
    return s

def mouth_neutral(seed):
    s = shape([(510, 905), (545, 900), (582, 905), (575, 918), (545, 924), (515, 918)], C['skin_d'], seed, w=3)
    s += ink([(502, 906), (528, 901), (545, 905), (565, 900), (590, 905)], 4.6, seed + 1)
    return s

def mouth_smug(seed):
    """Wide grin: lip rim, dark interior, gums, each tooth drawn, tongue."""
    out = [(474, 878), (545, 890), (620, 870), (612, 905), (582, 944), (544, 956), (506, 944), (482, 910)]
    sm = catmull(jit(out, seed), 8, True); d = pathd(sm); cid = nid()
    s = f'<clipPath id="{cid}"><path d="{d}"/></clipPath><path d="{d}" fill="{C["mouth"]}"/><g clip-path="url(#{cid})">'
    s += f'<ellipse cx="546" cy="950" rx="44" ry="18" fill="{C["red"]}"/>'  # tongue
    s += f'<path d="M470,870 Q545,902 625,862 L625,880 Q545,918 470,890 Z" fill="{C["red"]}"/>'  # gums
    for i in range(8):  # upper teeth, one by one
        x = 486 + i * 16; y = 885 + 9 * math.sin(math.pi * (i + .5) / 8) - 2
        tp = [(x, y), (x + 15, y + 1), (x + 14, y + 18), (x + 7, y + 21), (x + 1, y + 18)]
        s += shape(tp, C['cream'], seed + 20 + i, w=1.8)
    for i in range(5):  # lower teeth
        x = 512 + i * 14; y = 935 - 4 * math.sin(math.pi * (i + .5) / 5)
        s += shape([(x, y), (x + 13, y), (x + 12, y + 14), (x + 1, y + 14)], C['cream_d'], seed + 40 + i, w=1.6)
    s += '</g>' + outline(jit(out, seed), 5, seed + 1, 2)
    s += ink([(468, 872), (462, 896), (470, 918)], 3.4, seed + 7, FINE) + ink([(626, 862), (634, 888), (624, 914)], 3.4, seed + 8, FINE)
    return s

def head(mode, seed=100):
    s = shape(HEAD, C['skin'], seed, C['skin_d'], 4.4, cut=.17, light=(478, 540, 78, 46))
    s += ''.join(ink([(452, y), (540, y - 12), (630, y)], 2.4, seed + 10 + i, FINE, .8) for i, y in enumerate((572, 600, 628)))
    s += ticks(420, 830, 45, 40, 14, seed + 20, 6) + ticks(668, 828, 42, 40, 14, seed + 21, 6)
    s += ink([(496, 840), (468, 884), (458, 940)], 3.2, seed + 30) + ink([(592, 840), (628, 884), (636, 940)], 3.2, seed + 31)  # nose-to-jowl folds
    s += ink([(452, 984), (560, 1012), (664, 980)], 3.6, seed + 32)  # second chin
    s += ink([(500, 1004), (560, 1020), (622, 1002)], 2.4, seed + 33, FINE, .8)
    smug = mode == 'smug'
    for i, (ex, ey) in enumerate(EYES):
        s += eye(ex, ey, seed + 40 + i * 10, .62 if smug else .38, look=6 if smug else 3, closed=(mode == 'blink'))
    if smug:
        s += ink([(448, 760), (486, 748), (526, 760)], 2.6, seed + 60, FINE) + ink([(562, 756), (598, 744), (640, 756)], 2.6, seed + 61, FINE)  # cheeks pushed up
    s += brow(450, 528, 668, seed + 70, lift=14 if smug else 0, tilt=6 if smug else 0)
    s += brow(562, 642, 664, seed + 71, lift=-6 if smug else 0, tilt=-4 if smug else 0)
    s += nose(seed + 80) + spectacles(seed + 90)
    s += mouth_smug(seed + 110) if smug else mouth_neutral(seed + 110)
    # front hair locks over the sides of the face
    hl = [(356, 590), (334, 650), (322, 730), (310, 810), (298, 880), (290, 950), (300, 1012), (322, 994), (332, 1042), (352, 988), (368, 1010), (378, 940), (372, 860), (378, 780), (386, 700), (398, 620)]
    for k, pts in enumerate((hl, [(1080 - x, y) for x, y in hl])):
        s += shape(pts, C['cream'], seed + 130 + k, C['cream_d'], 3.4, cut=0 if k else .4)
        s += ticks(sum(p[0] for p in pts) / len(pts), 800, 14, 170, 14, seed + 140 + k, 16, 2, FINE, math.pi / 2, .7)
    return s

def hair_back(seed=300):
    pts = [(352, 560), (300, 616), (268, 690), (244, 780), (250, 860), (232, 930), (246, 990), (230, 1040), (262, 1030), (276, 1074), (300, 1030), (322, 1070), (346, 1004), (342, 880)]
    s = ''
    for k, p in enumerate((pts, [(1080 - x, y) for x, y in pts])):
        s += shape(p, C['cream'], seed + k, C['cream_d'], 3.6, cut=-.1 if k else .3)
        s += ticks(sum(q[0] for q in p) / len(p), 840, 26, 170, 20, seed + 10 + k, 18, 2, FINE, math.pi / 2, .7)
    return s

def body(seed=400):
    coat = [(330, 990), (430, 1010), (540, 1040), (650, 1010), (750, 990), (860, 1060), (930, 1250), (962, 1500), (985, 1800),
            (1010, 2080), (70, 2080), (95, 1800), (118, 1500), (150, 1250), (220, 1060)]
    s = shape(coat, C['red'], seed, C['red_d'], 4.6, cut=.1)
    s += dashrows(160, 1120, 900, 1700, 16, 14, seed + 1, 9, 1.8, FINE, .45, .25)  # wool
    s += shape([(492, 1110), (588, 1110), (622, 1720), (458, 1720)], C['gold'], seed + 2, C['gold_d'], 3.6, cut=.05)  # waistcoat
    for i in range(5):
        y = 1170 + i * 95; s += shape(blobpts(540 + i * 3, y, 12, 11, seed + 10 + i, 8, .05), C['gold'], seed + 10 + i, w=2.6) + sparkle(536 + i * 3, y - 4, 4)
    s += ink([(470, 1060), (440, 1250), (455, 1450), (470, 1720)], 4, seed + 20) + ink([(612, 1060), (640, 1250), (628, 1450), (614, 1720)], 4, seed + 21)  # lapels
    s += shape([(466, 996), (612, 996), (604, 1108), (562, 1150), (540, 1160), (518, 1150), (476, 1108)], C['cream'], seed + 30, C['cream_d'], 3.6, cut=.1)  # stock
    s += ticks(540, 1080, 50, 50, 10, seed + 31, 10, 2, FINE, math.pi / 2)
    return s

SHOULDER = (750, 1040)
def arm_down(seed=500):
    s = shape([(722, 1030), (802, 1020), (872, 1120), (938, 1300), (904, 1362), (842, 1342), (772, 1180), (732, 1100)], C['red'], seed + 40, C['red_d'], 4.2, cut=-.05)
    s += dashrows(780, 1120, 900, 1300, 5, 4, seed + 41, 9, 1.8, FINE, .45, .6)
    s += shape([(846, 1288), (934, 1318), (904, 1384), (842, 1448), (774, 1450), (764, 1404), (818, 1340)], C['red'], seed, C['red_d'], 4.2, cut=0)
    s += shape([(770, 1400), (826, 1394), (846, 1452), (782, 1462)], C['cream'], seed + 1, C['cream_d'], 3, cut=.1)  # cuff
    return s + hand_mug()

def arm_up(seed=550):
    """Own drawn pose: the toast changes the silhouette, so it is not a rotated rig part."""
    s = shape([(722, 1030), (800, 1018), (900, 1100), (972, 1196), (956, 1252), (900, 1256), (800, 1170), (735, 1100)], C['red'], seed, C['red_d'], 4.2, cut=-.05)
    s += dashrows(790, 1090, 940, 1220, 4, 4, seed + 1, 9, 1.8, FINE, .45, .4)
    s += shape([(904, 1250), (972, 1214), (964, 1130), (944, 1040), (884, 1022), (872, 1090), (888, 1170)], C['red'], seed + 2, C['red_d'], 4.2, cut=.1)
    s += shape([(874, 1012), (940, 1006), (950, 1052), (880, 1060)], C['cream'], seed + 3, C['cream_d'], 3, cut=.1)  # cuff
    return s + f'<g transform="translate(108,-432)">{hand_mug()}</g>'

def hand_mug(seed=600):
    """Lit hand gripping a gold tankard: padded fingers, knuckle ticks, short dark nails, a ring."""
    s = shape([(640, 1318), (752, 1318), (758, 1478), (634, 1478)], C['gold'], seed, C['gold_d'], 4.2, cut=.08, light=(662, 1360, 14, 60))
    s += shape(blobpts(696, 1318, 60, 13, seed + 1, 12, .03), '#efc463', seed + 1, w=3.2)
    s += f'<ellipse cx="696" cy="1312" rx="52" ry="9" fill="{C["cream"]}"/>' + ticks(696, 1308, 40, 6, 8, seed + 2, 5, 1.6, FINE, 0, .6)  # foam
    s += ink([(636, 1380), (756, 1382)], 3, seed + 3) + ink([(634, 1440), (758, 1442)], 3, seed + 4) + sparkle(660, 1352, 13)
    s += shape([(752, 1340), (800, 1342), (812, 1420), (756, 1440)], C['gold_d'], seed + 5, w=3.4)  # handle
    s += shape([(744, 1352), (806, 1346), (836, 1396), (826, 1452), (782, 1462), (746, 1440)], C['skin'], seed + 6, C['skin_d'], 3.8, cut=.12)  # palm
    for i in range(4):  # padded fingers curled over the front of the mug
        y = 1362 + i * 22
        s += shape(blobpts(752, y, 18, 11, seed + 10 + i, 10, .06), C['skin'], seed + 10 + i, w=3)
        s += ink([(736, y - 4), (733, y + 4)], 3, seed + 20 + i) + f'<ellipse cx="737" cy="{y}" rx="4" ry="5" fill="{C["mouth"]}"/>'  # nail stops at tip
        s += ink([(758, y - 9), (763, y - 4)], 1.8, seed + 30 + i, FINE)  # knuckle crease
    s += shape([(760, 1384), (772, 1382), (774, 1396), (760, 1398)], C['gold'], seed + 40, w=1.6) + sparkle(766, 1386, 5)  # ring
    s += shape(blobpts(790, 1352, 22, 13, seed + 41, 10, .05), C['skin'], seed + 41, C['skin_d'], 3)  # thumb
    return s

# ---------------- set: the tavern back room, evening ----------------
def back(seed=700):
    s = f'<rect x="-150" y="-150" width="1380" height="2220" fill="{C["blue"]}"/>'
    for i in range(14):  # vertical planks: seams + grain ticks
        x = -150 + i * 105; s += ink([(x, -150), (x + 3, 700), (x - 2, 2070)], 3.2, seed + i, INK, .9, taper=False)
        s += ticks(x + 52, 960, 40, 1000, 26, seed + 40 + i, 14, 1.8, C['blue_d'], math.pi / 2, .9)
    # warm patch where the window light falls; mullion shadows cut through it
    s += f'<polygon points="430,400 830,330 1230,900 1230,1500 860,1560" fill="{C["skin"]}" opacity=".92"/>'
    s += f'<polygon points="610,368 650,361 1050,1080 1010,1100" fill="{C["blue"]}"/><polygon points="520,880 1230,1110 1230,1150 540,925" fill="{C["blue"]}"/>'
    for i in range(6):
        x = 520 + i * 120; s += ink([(x, 380 + i * 30), (x + 60, 1500)], 2.6, seed + 200 + i, C['red_d'], .5, taper=False)
    # window, upper-left
    s += shape([(10, 280), (330, 260), (340, 690), (20, 700)], C['gold_d'], seed + 300, w=4.2)
    s += shape([(40, 310), (300, 295), (310, 660), (48, 668)], C['cream'], seed + 301, w=3.4)
    s += ink([(170, 300), (176, 664)], 9, seed + 302, C['gold_d'], taper=False) + ink([(44, 480), (306, 472)], 9, seed + 303, C['gold_d'], taper=False)
    s += f'<circle cx="245" cy="380" r="52" fill="#fbf3dc"/><circle cx="245" cy="380" r="34" fill="{C["cream"]}"/>'  # moon with a soft halo
    s += f'<polygon points="300,300 310,660 860,1560 1230,1500 830,330" fill="#fbf3dc" opacity=".07"/>'  # beam in the air
    # shelf with jugs, right
    s += shape([(700, 540), (1230, 528), (1230, 566), (702, 576)], C['gold_d'], seed + 400, w=3.6) + dashrows(720, 540, 1220, 566, 2, 9, seed + 401, 12, 1.6, INK, .5)
    s += shape([(760, 540), (750, 470), (770, 420), (812, 412), (840, 470), (830, 540)], C['cream'], seed + 410, C['cream_d'], 3.8)
    s += shape([(980, 538), (960, 470), (990, 400), (1010, 360), (1030, 400), (1060, 470), (1040, 538)], C['red'], seed + 411, C['red_d'], 3.8)
    s += sparkle(992, 430, 10)
    return s

def table(seed=800):
    s = shape([(-160, 1450), (1240, 1438), (1240, 1580), (-160, 1590)], C['gold'], seed, C['gold_d'], 4.4, cut=.35)
    s += shape([(-160, 1586), (1240, 1576), (1240, 2090), (-160, 2090)], C['gold_d'], seed + 1, w=4.4)
    s += ink([(-160, 1520), (1240, 1510)], 2.8, seed + 2, INK, .8, taper=False) + ink([(-160, 1760), (1240, 1750)], 3, seed + 3, INK, .8, taper=False)
    s += ticks(540, 1515, 680, 50, 40, seed + 4, 18, 1.8, FINE, 0, .7) + ticks(540, 1820, 680, 220, 60, seed + 5, 22, 2, INK, 0, .6)
    # coins for the fine
    for i in range(4):
        s += shape(blobpts(560, 1508 - i * 9, 34, 11, seed + 20 + i, 12, .02), C['gold'], seed + 20 + i, C['gold_d'], 3, cut=.3)
    s += shape(blobpts(626, 1522, 30, 10, seed + 30, 12, .02), C['gold'], seed + 30, C['gold_d'], 3, cut=.3) + sparkle(548, 1478, 10)
    # candlestick, left
    s += shape(blobpts(190, 1450, 62, 16, seed + 40, 12, .03), C['gold'], seed + 40, C['gold_d'], 3.6, cut=.1)
    s += shape([(176, 1440), (204, 1440), (210, 1398), (170, 1398)], C['gold'], seed + 41, C['gold_d'], 3.2) + sparkle(182, 1418, 9)
    s += shape([(172, 1400), (208, 1400), (206, 1230), (174, 1232)], C['cream'], seed + 42, C['cream_d'], 3.6, cut=.1)
    s += ink([(190, 1232), (191, 1212)], 3, seed + 43)
    # left forearm + shaded hand resting on the table
    s += shape([(-60, 1330), (120, 1360), (300, 1440), (288, 1500), (110, 1470), (-60, 1440)], C['red'], seed + 50, C['red_d'], 4.2, cut=.2)
    s += shape([(270, 1432), (318, 1426), (330, 1494), (276, 1506)], C['cream'], seed + 51, C['cream_d'], 3, cut=0)
    s += shape([(318, 1444), (380, 1450), (420, 1470), (424, 1500), (380, 1510), (322, 1500)], C['skin_d'], seed + 52, w=3.6)
    for i in range(4):
        x = 360 + i * 18
        s += ink([(x, 1478), (x + 3, 1500)], 1.8, seed + 60 + i, FINE) + f'<ellipse cx="{x + 12}" cy="1503" rx="5" ry="3.5" fill="{C["mouth"]}"/>'
    return s

def flame():
    return (f'<ellipse cx="190" cy="1180" rx="46" ry="60" fill="#fbf3dc" opacity=".16"/>'
            + shape([(190, 1130), (203, 1170), (205, 1198), (190, 1214), (175, 1198), (177, 1170)], '#ffe9a8', 3, w=2.4)
            + shape([(190, 1172), (197, 1192), (190, 1206), (183, 1192)], C['gold'], 4, line=False))

LAYERS = {  # name: (svg, parallax)
    'back': (back, .82), 'hairback': (hair_back, 1), 'body': (body, 1), 'head_neutral': (lambda: head('neutral'), 1),
    'head_blink': (lambda: head('blink'), 1), 'head_smug': (lambda: head('smug'), 1), 'arm_down': (arm_down, 1),
    'arm_up': (arm_up, 1), 'table': (table, 1.12), 'flame': (flame, 1.12)}

def build():
    for name, (fn, _) in LAYERS.items():
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{1380 * S}" height="{2220 * S}" viewBox="-{PAD} -{PAD} 1380 2220">{fn()}</svg>'
        p = os.path.join(LD, name); open(p + '.svg', 'w').write(svg)
        subprocess.run(['rsvg-convert', '-o', p + '.png', p + '.svg'], check=True)
        im = Image.open(p + '.png').convert('RGBA'); bb = im.getbbox()
        im.crop(bb).save(p + '.png'); open(p + '.box', 'w').write(f'{bb[0]} {bb[1]}')
        print('layer', name, bb)

# ---------------- animation ----------------
_cache = {}
def lay(name):
    if name not in _cache:
        p = os.path.join(LD, name); ox, oy = map(int, open(p + '.box').read().split())
        _cache[name] = (Image.open(p + '.png'), ox, oy)
    return _cache[name]

def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def spring(t, k=.35):  # snaps in about a frame, overshoots, settles
    if t <= 0: return 0.0
    return 1 - math.exp(-t / k * 3.2) * math.cos(t / k * 6.0)

def camera(f):
    t = f / FPS
    if f < 100:
        u = ease(f / 99); z = 1.06 + .09 * u; c = (540 + 8 * u, 1010 - 50 * u)
    else:
        sp = spring((f - 100) / FPS); z0, c0 = 1.15, (548, 960); z1, c1 = 1.34, (575, 905)
        z = z0 + (z1 - z0) * sp; c = (c0[0] + (c1[0] - c0[0]) * sp, c0[1] + (c1[1] - c0[1]) * sp)
        u = ease((f - 110) / 140); z += .05 * u; c = (c[0] + 18 * u, c[1] + 25 * u)
        if f >= 256:  # pull back to show the coins on "Or pay up."
            v = ease((f - 256) / 12); z = z + (1.12 - z) * v; c = (c[0] + (540 - c[0]) * v, c[1] + (1050 - c[1]) * v)
    c = (c[0] + 5 * math.sin(t * .9), c[1] + 4 * math.sin(t * .7 + 1))  # never still
    hw, hh = W / 2 / z, H / 2 / z  # clamp inside the set
    return z, (min(max(c[0], -PAD + hw), 1230 - hw), min(max(c[1], -PAD + hh), 2070 - hh))

def M(a=1, b=0, c=0, d=0, e=1, f=0): return np.array([[a, b, c], [d, e, f], [0, 0, 1.]])
def rot_about(px, py, ang, tx=0, ty=0, sx=1, sy=1):
    ca, sa = math.cos(ang), math.sin(ang)
    return M(1, 0, px + tx, 0, 1, py + ty) @ M(ca, -sa, 0, sa, ca, 0) @ M(sx, 0, 0, 0, sy, 0) @ M(1, 0, -px, 0, 1, -py)

def place(frame, name, part, cam, k):
    im, ox, oy = lay(name); z, (cx, cy) = cam
    ckx, cky = W / 2 + k * (cx - W / 2), H / 2 + k * (cy - H / 2); zk = 1 + (z - 1) * k
    src2world = M(1 / S, 0, (ox / S) - PAD, 0, 1 / S, (oy / S) - PAD)
    world2scr = M(zk, 0, W / 2 - zk * ckx, 0, zk, H / 2 - zk * cky)
    inv = np.linalg.inv(world2scr @ part @ src2world)
    t = im.transform((W, H), Image.AFFINE, tuple(inv[:2].ravel()), Image.BICUBIC)
    frame.alpha_composite(t)

CAPS = ['Philadelphia, 1727.', 'Ben Franklin', 'wants smarter friends.', 'So: a club.', 'Twelve members.',
        'Every Friday night.', 'One rule:', 'never contradict.', 'Or pay up.']
CHUNK = 33

def motes(frame, cam, f):
    z, (cx, cy) = cam; k = .82; ckx, cky = W / 2 + k * (cx - W / 2), H / 2 + k * (cy - H / 2); zk = 1 + (z - 1) * k
    d = ImageDraw.Draw(frame, 'RGBA'); r = R(7)
    for i in range(46):
        x0, y0, sp = r.uniform(380, 1200), r.uniform(380, 1500), r.uniform(4, 12)
        x = x0 + 18 * math.sin(f / 40 + i); y = (y0 + sp * f / FPS * 3) % 1500 + 300
        if y < 380 + (x - 430) * 0.9 - 200: continue
        sx, sy = W / 2 + zk * (x - ckx), H / 2 + zk * (y - cky); rr = 1.6 + (i % 3)
        d.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=(251, 243, 220, 150))

# finish pass
_noise = {}
def lowfreq(seed):
    if seed not in _noise:
        g = np.random.default_rng(seed).random((40, 24)).astype(np.float32)
        _noise[seed] = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    return _noise[seed]

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = 1 - .3 * np.clip(((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2, 0, 2) ** 1.2 / 2

def finish(im, f):
    im = im.filter(ImageFilter.GaussianBlur(.9)).filter(ImageFilter.UnsharpMask(5, 60, 0))
    a = np.asarray(im, np.float32) / 255
    ph = f / 90; i0 = int(ph); fr = ph - i0  # slow mottling on flat fills
    n = lowfreq(i0) * (1 - fr) + lowfreq(i0 + 1) * fr
    a *= (1 + .05 * (n - .5))[..., None]
    y = (a @ np.array([.299, .587, .114], np.float32))[..., None]
    ch = a - y  # colour blurred more than brightness
    chb = np.asarray(Image.fromarray(np.clip((ch + .5) * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.6)), np.float32) / 255 - .5
    a = y + chb
    a[..., 0] = np.roll(a[..., 0], 2, 1); a[..., 2] = np.roll(a[..., 2], -2, 1)  # 2 px off-register
    br = np.clip(y - .72, 0, 1) / .28
    bl = np.asarray(Image.fromarray((br[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
    a += .14 * bl[..., None] * np.array([1, .9, .7], np.float32)  # gentle bloom
    a *= np.array([1.03, 1, .93], np.float32)  # warm
    lift = np.array([.085, .045, .03], np.float32); a = lift + a * (1 - lift)  # blacks to deep brown
    a *= VIG[..., None]
    a += np.random.default_rng(f).normal(0, .016, (H, W, 1)).astype(np.float32)  # grain, brightness only
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

FONT = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf', 86)
def caption(im, f):
    i = min(f // CHUNK, len(CAPS) - 1); age = f - i * CHUNK
    d = ImageDraw.Draw(im, 'RGBA'); txt = CAPS[i]; al = 120 if age < 3 else 255
    bb = d.textbbox((0, 0), txt, font=FONT, stroke_width=9); w = bb[2] - bb[0]
    d.text(((W - w) / 2, 1190), txt, font=FONT, fill=(255, 226, 26, al), stroke_width=9, stroke_fill=(23, 11, 8, al))

def frame(f):
    t = f / FPS; cam = camera(f); im = Image.new('RGBA', (W, H))
    place(im, 'back', np.eye(3), cam, .82); motes(im, cam, f)
    breath = math.sin(2 * math.pi * t / 3.0)
    chuckle = 5 * abs(math.sin((f - 104) / FPS * 2 * math.pi * 2.2)) * math.exp(-(f - 104) / 20) if f >= 104 else 0
    if f >= 262: chuckle += 4 * abs(math.sin((f - 262) / FPS * 2 * math.pi * 2.2)) * math.exp(-(f - 262) / 18)
    bodyM = rot_about(540, 1700, 0, 0, -2 * breath - chuckle, 1, 1 + .004 * breath)
    smug = f >= 100
    hang = math.radians(-.6 * breath) + (math.radians(-7) * spring((f - 100) / FPS, .3) if smug else 0)  # chin up, head cocked
    headM = bodyM @ rot_about(540, 1000, hang, 0, (-10 * spring((f - 100) / FPS, .3) if smug else 0))
    blink = f in range(40, 45) or f in range(84, 88)
    hn = 'head_smug' if smug else ('head_blink' if blink else 'head_neutral')
    place(im, 'hairback', headM, cam, 1); place(im, 'body', bodyM, cam, 1); place(im, hn, headM, cam, 1)
    if f < 132: place(im, 'arm_down', bodyM, cam, 1)
    else:  # snap to the toast pose, overshoot on a spring, then a small sway
        sp = spring((f - 132) / FPS, .28)
        place(im, 'arm_up', bodyM @ rot_about(*SHOULDER, math.radians(18) * (1 - sp) + math.radians(1.5 * math.sin(t * 3))), cam, 1)
    fl = 1 + .1 * math.sin(t * 17) + .06 * math.sin(t * 29 + 1)
    place(im, 'table', np.eye(3), cam, 1.12)
    place(im, 'flame', rot_about(190, 1214, math.radians(3 * math.sin(t * 11)), 0, 0, 1 + .04 * math.sin(t * 23), fl), cam, 1.12)
    out = finish(im.convert('RGB'), f); caption(out, f)
    return out

if __name__ == '__main__':
    if 'build' in sys.argv: build()
    if 'stills' in sys.argv:
        fs = [int(x) for x in sys.argv[sys.argv.index('stills') + 1].split(',')]
        for f in fs: frame(f).save(os.path.join(ROOT, f'still_{f:03d}.png'))
    if 'video' in sys.argv:
        from multiprocessing import Pool
        out = os.path.join(ROOT, 'toon-test-franklin-10s.mp4')
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                               '-i', '-', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
        with Pool(8) as p:
            for i, im in enumerate(p.imap(frame, range(N), chunksize=4)):
                ff.stdin.write(im.tobytes())
                if i % 50 == 0: print('frame', i, flush=True)
        ff.stdin.close(); ff.wait(); print(out)
