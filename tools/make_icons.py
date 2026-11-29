"""Draw the suite's toolbar icons in one visual language and write them into each
add-in's resources folder (16/32/64 px + @2x, plus a -dark variant for the dark theme).

Style: slate line glyph, one orange accent for "what the tool makes", transparent
background, drawn on a 256 canvas and downsampled (LANCZOS) so 16 px stays legible.
Run with py -3.10 (PIL). Writes previews to fusion-psd-suite/assets/icons_sheet.png.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
N = 256
W = 20                      # stroke at 256 -> 1.25 px at 16
SLATE = (58, 74, 92, 255)
SLATE_D = (205, 214, 224, 255)
ORANGE = (232, 116, 42, 255)
FILL = (58, 74, 92, 40)
FILL_D = (205, 214, 224, 50)
ORF = (232, 116, 42, 90)


class Pen:
    def __init__(self, dark):
        self.im = Image.new('RGBA', (N, N), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)
        self.s = SLATE_D if dark else SLATE
        self.f = FILL_D if dark else FILL

    def col(self, accent):
        return ORANGE if accent else self.s

    def line(self, pts, accent=False, w=W, closed=False):
        pts = list(pts)
        if closed:
            pts = pts + [pts[0]]
        self.d.line(pts, fill=self.col(accent), width=w, joint='curve')
        r = w / 2 - 0.5
        for x, y in (pts if not closed else pts[:-1]):
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=self.col(accent))

    def poly(self, pts, accent=False, fill=True, w=W):
        if fill:
            self.d.polygon(pts, fill=ORF if accent else self.f)
        self.line(pts, accent, w, closed=True)

    def ell(self, box, accent=False, fill=False, w=W):
        self.d.ellipse(box, outline=self.col(accent), width=w,
                       fill=(ORF if accent else self.f) if fill else None)

    def arc(self, box, a0, a1, accent=False, w=W):
        self.d.arc(box, a0, a1, fill=self.col(accent), width=w)

    def dot(self, x, y, r=14, accent=False):
        self.d.ellipse([x - r, y - r, x + r, y + r], fill=self.col(accent))

    def curve(self, f, n=60, accent=False, w=W):
        self.line([f(i / (n - 1)) for i in range(n)], accent, w)


def blob(cx, cy, rx, ry, k=0.12, ph=0.0, n=72):
    return [(cx + rx * (1 + k * math.sin(3 * t + ph)) * math.cos(t),
             cy + ry * (1 + k * math.sin(3 * t + ph)) * math.sin(t))
            for t in [2 * math.pi * i / n for i in range(n)]]


# --------------------------------------------------------------------------- #
# glyphs
# --------------------------------------------------------------------------- #

def g_mesh_to_part(p):
    # left: triangulated half; right: smooth half (the solid it becomes)
    p.arc([40, 40, 216, 216], 270, 90, True)
    p.line([(128, 40), (128, 216)], True)
    pts = [(128, 40), (66, 66), (40, 128), (66, 190), (128, 216)]
    p.line(pts)
    for a, b in [((128, 40), (66, 128)), ((66, 66), (66, 128)), ((40, 128), (66, 128)),
                 ((66, 190), (66, 128)), ((128, 216), (66, 128)), ((128, 128), (66, 128)),
                 ((66, 66), (128, 128)), ((66, 190), (128, 128))]:
        p.line([a, b], w=12)


def g_wrap(p):
    p.poly(blob(128, 132, 58, 50, 0.18, 0.4))
    p.line(blob(128, 132, 98, 90, 0.08, 0.4), True, closed=True)


def g_registration(p):
    p.poly(blob(104, 140, 62, 52, 0.16, 0.2))
    p.poly(blob(152, 112, 62, 52, 0.16, 0.2), True)
    p.line([(40, 214), (84, 214)], w=14)
    p.line([(62, 192), (62, 236)], w=14)


def g_polygon_trim(p):
    for x in (56, 104, 152, 200):
        p.line([(x, 48), (x, 208)], w=10)
    for y in (48, 96, 144, 192):
        p.line([(40, y), (216, y)], w=10)
    p.poly([(72, 70), (190, 60), (206, 150), (130, 206), (60, 168)], True)


def g_fit_cylinder(p):
    p.ell([66, 32, 190, 84], True)
    p.line([(66, 58), (66, 198)], True)
    p.line([(190, 58), (190, 198)], True)
    p.arc([66, 172, 190, 224], 0, 180, True)
    for x, y in [(52, 120), (204, 100), (92, 150), (160, 140), (120, 110), (208, 176), (46, 186)]:
        p.dot(x, y, 12)


def g_fit_plane(p):
    p.poly([(36, 160), (120, 112), (220, 136), (136, 196)], True)
    for x, y in [(64, 150), (110, 128), (176, 140), (130, 176), (196, 124), (90, 172)]:
        p.dot(x, y - 34, 12)


def g_axis_cylinder(p):
    for y in range(20, 240, 44):
        p.line([(128, y), (128, y + 22)], w=14)
    p.ell([60, 54, 196, 104], True)
    p.line([(60, 79), (60, 186)], True)
    p.line([(196, 79), (196, 186)], True)
    p.arc([60, 162, 196, 212], 0, 180, True)


def g_intersection_sketch(p):
    p.ell([28, 60, 168, 200], fill=True)
    p.ell([92, 44, 228, 180], fill=True)
    p.arc([28, 60, 168, 200], 300, 60, True, w=26)


def g_outline_patch(p):
    surf = [(30, 150), (90, 80), (226, 100), (170, 200), (60, 214)]
    p.poly(surf)
    p.line(blob(126, 150, 54, 32, 0.15, 1.0), True, closed=True)
    p.d.polygon(blob(126, 150, 54, 32, 0.15, 1.0), fill=ORF)


def g_alpha_shape(p):
    for y, rx in [(56, 50), (128, 76), (200, 58)]:
        p.ell([128 - rx, y - 20, 128 + rx, y + 20], True)
    p.curve(lambda t: (128 - (50 + 26 * math.sin(math.pi * t) + 8 * t), 56 + 144 * t))
    p.curve(lambda t: (128 + (50 + 26 * math.sin(math.pi * t) + 8 * t), 56 + 144 * t))


def g_lattice(p):
    a, b = 48, 208
    m = (a + b) / 2
    for x in (a, m, b):
        p.line([(x, a), (x, b)], w=14)
    for y in (a, m, b):
        p.line([(a, y), (b, y)], w=14)
    p.line([(a, a), (b, b)], True, w=14)
    p.line([(a, b), (b, a)], True, w=14)
    for x in (a, m, b):
        for y in (a, m, b):
            p.dot(x, y, 16, accent=(x == m and y == m))


def _bone_shape():
    pts = []
    for i in range(41):
        t = i / 40
        x = 40 + 176 * t
        hw = 18 + 26 * (math.exp(-((t - 0.02) / 0.13) ** 2) + math.exp(-((t - 0.98) / 0.13) ** 2))
        pts.append((x, 128 - hw))
    pts += [(x, 256 - y) for x, y in reversed(pts)]
    return pts


def g_bone_curve(p):
    p.poly(_bone_shape())
    p.curve(lambda t: (70 + 116 * t, 128 + 34 * math.sin(math.pi * t * 1.2 + 0.3)), accent=True, w=24)


def g_bone_base(p):
    p.poly(_bone_shape())
    p.poly([(82, 70), (174, 70), (186, 104), (70, 104)], True)


def g_bone_screw(p):
    p.poly([(64, 36), (192, 36), (176, 74), (80, 74)])
    p.line([(108, 52), (148, 52)], True, w=16)
    p.line([(100, 74), (100, 194), (128, 232), (156, 194), (156, 74)])
    for y in range(92, 196, 26):
        p.line([(92, y + 12), (164, y)], w=14)


def g_fibula(p):
    # mandible arc reconstructed by straight segments
    p.arc([36, 20, 220, 236], 20, 160, False, w=W)
    segs = [(48, 152), (84, 200), (172, 200), (208, 152)]
    p.line(segs, True, w=26)
    for x, y in segs[1:-1]:
        p.line([(x, y - 22), (x, y + 22)], w=12)


def g_spiral_bevel(p):
    p.poly([(40, 196), (216, 196), (164, 72), (92, 72)])
    for i in range(5):
        t = (i + 0.5) / 5
        x0 = 40 + 176 * t
        x1 = 92 + 72 * t
        p.curve(lambda u, x0=x0, x1=x1: (x0 + (x1 - x0) * u - 14 * math.sin(math.pi * u),
                                          196 - 124 * u), accent=True, w=12)
    p.ell([108, 36, 148, 76], fill=True)


def g_batch_stl(p):
    for k, off in enumerate((48, 24, 0)):
        x0, y0 = 60 + off, 36 + off
        p.poly([(x0, y0), (x0 + 96, y0), (x0 + 120, y0 + 24), (x0 + 120, y0 + 150),
                (x0, y0 + 150)], accent=(k == 2), fill=(k == 2))


def g_planner(p):
    # osteotomy: bone, a cut plane, two screw trajectories
    p.poly(_bone_shape())
    p.line([(104, 40), (152, 216)], True, w=24)
    p.line([(70, 70), (78, 186)], w=12)
    p.line([(190, 70), (182, 186)], w=12)


ICONS = {
    'MeshToPart/resources/MeshToPart': g_mesh_to_part,
    'MeshToPart/resources/Wrap': g_wrap,
    'GlobalRegistration/resources/GlobalRegistration': g_registration,
    'PolygonTrim/resources/PolygonTrim': g_polygon_trim,
    'FitPrimitives/resources/FitPrimitives/cylinder': g_fit_cylinder,
    'FitPrimitives/resources/FitPrimitives/plane': g_fit_plane,
    'FitPrimitives/resources/FitPrimitives': g_fit_cylinder,
    'AxisCylinder/resources/AxisCylinder': g_axis_cylinder,
    'IntersectionSketch/resources/IntersectionSketch': g_intersection_sketch,
    'OutlinePatch/resources/OutlinePatch': g_outline_patch,
    'AlphaShape/resources/AlphaShape': g_alpha_shape,
    'VoronoiLattice/resources/Lattice': g_lattice,
    'BoneGuide/resources/curve': g_bone_curve,
    'BoneGuide/resources/base': g_bone_base,
    'BoneScrew/resources/screw': g_bone_screw,
    'FibulaPlanner/resources/plan': g_fibula,
    'SpiralBevel/resources/SpiralBevel': g_spiral_bevel,
    'BatchSTLExport/resources/BatchSTLExport': g_batch_stl,
    'OsteotomyPlanner/resources/planner': g_planner,
}


def render(fn, dark):
    p = Pen(dark)
    fn(p)
    return p.im


def write(folder, fn):
    os.makedirs(folder, exist_ok=True)
    for f in os.listdir(folder):
        if f.endswith('.png'):
            os.remove(os.path.join(folder, f))
    for dark in (False, True):
        big = render(fn, dark)
        sfx = '-dark' if dark else ''
        for s in (16, 32, 64):
            big.resize((s, s), Image.LANCZOS).save(os.path.join(folder, '%dx%d%s.png' % (s, s, sfx)))
            big.resize((2 * s, 2 * s), Image.LANCZOS).save(
                os.path.join(folder, '%dx%d%s@2x.png' % (s, s, sfx)))


def sheet():
    names = list(ICONS)
    cell = 150
    im = Image.new('RGBA', (cell * len(names), cell * 2 + 30), (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    for k, n in enumerate(names):
        for row, bg in enumerate(((255, 255, 255), (45, 45, 48))):
            d.rectangle([k * cell, row * cell, (k + 1) * cell, (row + 1) * cell], fill=bg)
            ic = render(ICONS[n], row == 1)
            for j, s in enumerate((16, 32, 64)):
                sm = ic.resize((s, s), Image.LANCZOS)
                im.alpha_composite(sm, (k * cell + 8 + j * 40 - (0 if s < 64 else 4), row * cell + 40))
        d.text((k * cell + 4, 2 * cell + 8), n.split('/')[-1][:20], fill=(0, 0, 0))
    out = os.path.join(ROOT, 'fusion-psd-suite', 'assets', 'icons_sheet.png')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out)
    return out


if __name__ == '__main__':
    import sys
    if '--sheet' not in sys.argv:
        for rel, fn in ICONS.items():
            write(os.path.join(ROOT, rel), fn)
            print('wrote', rel)
    print(sheet())
