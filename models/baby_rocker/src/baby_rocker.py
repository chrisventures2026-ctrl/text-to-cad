"""Baby pillow rocker, from the hand sketch (three pages, inches) and the reference video and photos.

A stuffed fabric tube, thickest at the back (26 in around, ~8 in tall) and 21 in around at its
rounded ends, slimmer between them (the waist the baby lies along). Its cross-section is a
rounded triangle on a flat bottom panel, fuller on the side facing the baby. The two halves are
mirror images, joined at the back centre. Velcro (1 mm thick) covers the whole underside.

Two configurations of the same tube:
- `baby_rocker`: folded, as in the video and photos. The arms are pressed together side by side
  down the middle, leaving a teardrop-shaped opening behind the back bend; the top is a saddle,
  high at the back and at the ends, low at the waist.
- `baby_rocker_open`: the open U (horseshoe), 30 x 22 in.

Units are millimetres (1 in = 25.4 mm). The tube is the sewn cover's outside shape.
"""

import math

import build123d as bd
from cad import model

IN = 25.4

# The tube
BACK_CIRCUMFERENCE = model.param("back_circumference", 660.4, min=300, max=900, unit="mm")  # 26 in: as full as the front
WAIST_CIRCUMFERENCE = model.param("waist_circumference", 584.2, min=250, max=900, unit="mm")  # 23 in
END_CIRCUMFERENCE = model.param("end_circumference", 584.2, min=200, max=900, unit="mm")  # 23 in: the front rounds in (an oval from above)
WAIST_AT = model.param("waist_at", 0.25, min=0.08, max=0.42)  # where the waist is, end (0) to back centre (0.5)
ASPECT = model.param("aspect", 1.12, min=0.6, max=1.4)  # section height / width: the lobes stand taller than wide
INNER_BULGE = model.param("inner_bulge", 0.35, min=0, max=0.8)  # how much fuller the side facing the baby is
BACK_INNER = model.param("back_inner", -0.45, min=-0.8, max=0.8)  # the same at the back centre: squeezed where it bends
SQUEEZE_FROM = model.param("squeeze_from", 0.12, min=0.0, max=0.4)  # where the squeeze starts, end (0) to back centre (0.5)
VELCRO_THICKNESS = model.param("velcro_thickness", 1.0, min=0.5, max=3, unit="mm")

# Folded (the video): the arms pressed together, an opening behind the back bend
FOLDED_LENGTH = model.param("folded_length", 380.0, min=200, max=600, unit="mm")  # centreline, ends to back
PRESS = model.param("press", 25.0, min=0, max=30, unit="mm")  # how far the arms press into each other
ARMS_TOUCH = model.param("arms_touch", 0.35, min=0.2, max=0.8)  # how far back from the front the arms stay pressed together

# Open (the sketch): a horseshoe
HALF_WIDTH = model.param("half_width", 308.5, min=150, max=500, unit="mm")  # centreline, side to side: 30 in overall
HALF_DEPTH = model.param("half_depth", 248.0, min=150, max=500, unit="mm")  # centreline, front to back: 22 in overall
SWEEP = model.param("sweep", 250.0, min=180, max=300, unit="deg")  # how far round the tube goes

HALF_STATIONS = 16  # one half, end to back centre; the other half is its mirror image

# The cross-section, a rounded triangle: a bottom panel (where the velcro goes), flat or curved
# up into a rounded belly by BOTTOM_ROUND, then up the sides and over a narrower top. Points in
# (u across, v up), width 1 at the widest. One smooth closed curve (a loft needs one edge per
# section); the closely spaced points on the bottom hold its shape there.
BOTTOM_ROUND = model.param("bottom_round", 0.7, min=0, max=1)  # 0: a flat bottom panel; 1: as round as the top
BOTTOM = [(-0.40 + 0.05 * i, BOTTOM_ROUND * 0.16 * ((-0.40 + 0.05 * i) / 0.45) ** 2) for i in range(17)]
SIDE = [(0.46, 0.03 + 0.15 * BOTTOM_ROUND), (0.50, 0.22 + 0.06 * BOTTOM_ROUND), (0.44, 0.50), (0.28, 0.80), (0.0, 1.0)]
# The outer side (away from the baby) can be fuller: from SIDE's sloping triangle towards a round shoulder.
OUTER_ROUND = model.param("outer_round", 0.8, min=0, max=1)  # 0: the sloping triangle; 1: round
OUTER_BOW = model.param("outer_bow", 0.35, min=0, max=0.6)  # the outer side bows out by this much at mid-arm
BOW_FRONT = model.param("bow_front", 0.25, min=0, max=1)  # ...this share of it at the front ends
BOW_BACK = model.param("bow_back", 0.6, min=0, max=1)  # ...and this share of it round the back
BOW_PEAK = model.param("bow_peak", 0.25, min=0.1, max=0.4)  # where it is fullest, end (0) to back centre (0.5)
ROUND_SIDE = [SIDE[0], (0.53, 0.28 + 0.06 * BOTTOM_ROUND), (0.52, 0.55), (0.42, 0.80), (0.0, 1.0)]
OUTER_SIDE = [(a + (c - a) * OUTER_ROUND, b + (d - b) * OUTER_ROUND) for (a, b), (c, d) in zip(SIDE, ROUND_SIDE)]


def bulge_at(s, squeeze=True):
    """The inner side's fullness at s: full along the arms and, folded, squeezed round the back's
    tight bend (the open U's wide bend needs no squeeze)."""
    s = min(s, 1 - s)
    if not squeeze or s <= SQUEEZE_FROM:
        return INNER_BULGE
    t = (s - SQUEEZE_FROM) / (0.5 - SQUEEZE_FROM)
    return INNER_BULGE + (BACK_INNER - INNER_BULGE) * (1 - math.cos(math.pi * t)) / 2


def bow_at(s):
    """How far the outer side bows out at s: BOW_FRONT of OUTER_BOW at the front ends, all of it
    at BOW_PEAK, BOW_BACK of it round the back, eased between, so the outline from above is an
    oval: widest just behind the middle, narrowing to the front and round at the back."""
    s = min(s, 1 - s)
    if s <= BOW_PEAK:  # holds near the peak, falls away near the end: a convex, oval front
        return OUTER_BOW * (BOW_FRONT + (1 - BOW_FRONT) * math.sin(math.pi / 2 * s / BOW_PEAK))
    else:
        a, b, t = 1.0, BOW_BACK, (s - BOW_PEAK) / (0.5 - BOW_PEAK)
    return OUTER_BOW * (a + (b - a) * (1 - math.cos(math.pi * t)) / 2)


def widen(u, v, bulge, bow):
    """+u faces into the U, towards the baby (widened by `bulge`); -u faces out (widened by `bow`)."""
    return (u * (1 + bulge) if u > 0 else u * (1 + bow), v)


def unit_section(aspect, bulge=0.0, bow=0.0):
    right = [(u, v * aspect) for u, v in SIDE]
    left = [(-u, v * aspect) for u, v in reversed(OUTER_SIDE[:-1])]
    points = [widen(u, v, bulge, bow) for u, v in BOTTOM + right + left]
    return bd.Spline(*points, periodic=True)


UNIT_PERIMETER = None


def section_scale(circumference):
    """The width that gives a section this circumference (perimeter scales linearly)."""
    global UNIT_PERIMETER
    if UNIT_PERIMETER is None:
        UNIT_PERIMETER = unit_section(ASPECT).length
    return circumference / UNIT_PERIMETER


def circumference_at(s):
    """Around the tube at s in [0, 0.5], end to back centre: end, waist, back, eased between."""
    s = min(s, 1 - s)
    if s <= WAIST_AT:
        a, b, t = END_CIRCUMFERENCE, WAIST_CIRCUMFERENCE, s / WAIST_AT
    else:
        a, b, t = WAIST_CIRCUMFERENCE, BACK_CIRCUMFERENCE, (s - WAIST_AT) / (0.5 - WAIST_AT)
    return a + (b - a) * (1 - math.cos(math.pi * t)) / 2


def inner_reach(s):
    """How far the section at s reaches from the centreline towards the other arm."""
    return section_scale(circumference_at(s)) * 0.5 * (1 + bulge_at(s))


def open_path():
    """Half the horseshoe's centreline, from its end to the back centre on the YZ plane."""
    start = 90 - SWEEP / 2
    return bd.EllipticalCenterArc((0, 0), HALF_WIDTH, HALF_DEPTH, start, arc_size=90 - start)


def folded_path():
    """Half the folded centreline: the arm runs straight back from its end, pressed against the
    other one, then rounds the back. The slot between the arms opens where the inner side thins
    towards the back. Few points: a fat tube creases where its centreline turns sharply."""
    x_arm = inner_reach(0) - PRESS
    length = FOLDED_LENGTH
    return bd.Spline((x_arm, 0), (x_arm, ARMS_TOUCH * length), (0, length), tangents=[(0, 1), (-1, 0)])


def frame(path, s):
    """The centreline point at s in [0, 0.5], its tangent, and the inward normal."""
    t = min(max(s / 0.5, 0.0), 1.0)
    point = path @ t
    tangent = (path % t).normalized()
    inward = bd.Vector(-tangent.Y, tangent.X, 0)
    return point, tangent, inward


def section_frame(path, s, scale=1.0, push=0.0, squeeze=True):
    """The section's plane and its 2D outline at s: for a rounded end, shrunk about its centre and
    pushed past the end."""
    point, tangent, inward = frame(path, s)
    outline = unit_section(ASPECT, bulge_at(s, squeeze), bow_at(s)).scale(section_scale(circumference_at(s)))
    face = bd.make_face(outline)
    centre = face.center()
    if scale != 1.0:
        face = bd.Pos(centre) * bd.scale(bd.Pos(-centre) * face, scale)
    plane = bd.Plane(origin=point + tangent * push, x_dir=inward, z_dir=tangent)
    return plane, face, centre


def section(path, s, scale=1.0, push=0.0, squeeze=True):
    plane, face, _ = section_frame(path, s, scale, push, squeeze)
    return plane * face


def velcro_section(path, s, scale=1.0, push=0.0, squeeze=True):
    """A thin outline hugging the section's bottom panel from below, VELCRO_THICKNESS deep: the
    panel's own points, lowered just clear of the cover and again by the thickness."""
    plane, _, centre = section_frame(path, s, scale, push, squeeze)
    width, bulge, bow = section_scale(circumference_at(s)), bulge_at(s, squeeze), bow_at(s)
    panel = []
    for u, v in BOTTOM:
        wu, wv = widen(u, v, bulge, bow)
        local = bd.Vector(wu * width, wv * width)
        panel.append(centre + (local - centre) * scale)
    upper = [bd.Vector(q.X, q.Y - 0.3) for q in panel]
    lower = [bd.Vector(q.X, q.Y - 0.3 - VELCRO_THICKNESS) for q in panel]
    under, over = bd.Spline(*lower), bd.Spline(*reversed(upper))
    outline = bd.Wire([under, bd.Line(lower[-1], upper[-1]), over, bd.Line(upper[0], lower[0])])
    return plane * bd.make_face(outline)


# A rounded end: sections shrinking along a quarter circle past each end of the tube.
NOSE = [math.radians(a) for a in (35, 60, 78, 88)]


def stations(path):
    """(s, scale, push) of one half's sections: the rounded end, then end to back centre (s = 0.5,
    whose section lies in the YZ plane, so the mirrored halves meet there)."""
    end_radius = section_scale(circumference_at(0)) / 2
    cap = [(0, math.cos(a), -end_radius * math.sin(a)) for a in reversed(NOSE)]
    return cap + [(0.5 * i / HALF_STATIONS, 1.0, 0.0) for i in range(HALF_STATIONS + 1)]


def cushion_body(path, squeeze=True):
    """One half of the tube, from its rounded end to the back centre, and the shift that sits it
    on the floor (the spline sections dip a little)."""
    half = bd.loft([section(path, s, k, d, squeeze) for s, k, d in stations(path)])
    floor = bd.Pos(0, 0, -half.bounding_box().min.Z)
    return floor * half, floor


def velcro_body(path, floor, squeeze=True):
    """Velcro over the bottom panel, from where each rounded end begins to the back centre,
    VELCRO_THICKNESS thick, following a flat or a rounded bottom: a loft of thin outlines under
    each section's panel (the shrinking nose sections lift off the floor, so it stops there).
    Made on one half and mirrored."""
    body = [(s, k, d) for s, k, d in stations(path) if k == 1.0]
    strip = floor * bd.loft([velcro_section(path, s, k, d, squeeze) for s, k, d in body], ruled=True)
    return strip + strip.mirror(bd.Plane.YZ)


def rocker(path, label, squeeze=True):
    half, floor = cushion_body(path, squeeze)
    cushion = half + half.mirror(bd.Plane.YZ)
    cushion.label = "cushion"
    cushion.color = "#f2f2f2"
    velcro = velcro_body(path, floor, squeeze)
    velcro.label = "velcro_lining"
    velcro.color = "#3b6fd8"
    return bd.Compound(label=label, children=[cushion, velcro])


@model
def baby_rocker():
    return rocker(folded_path(), "baby_rocker")


@model
def baby_rocker_open():
    return rocker(open_path(), "baby_rocker_open", squeeze=False)


if __name__ == "__main__":
    baby_rocker()
    baby_rocker_open()
