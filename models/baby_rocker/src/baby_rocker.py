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
BACK_CIRCUMFERENCE = model.param("back_circumference", 660.4, min=300, max=900, unit="mm")  # 26 in
WAIST_CIRCUMFERENCE = model.param("waist_circumference", 520.7, min=250, max=900, unit="mm")  # 20.5 in
END_CIRCUMFERENCE = model.param("end_circumference", 533.4, min=200, max=900, unit="mm")  # 21 in
WAIST_AT = model.param("waist_at", 0.18, min=0.08, max=0.42)  # where the waist is, end (0) to back centre (0.5)
ASPECT = model.param("aspect", 1.03, min=0.6, max=1.3)  # section height / width
INNER_BULGE = model.param("inner_bulge", 0.35, min=0, max=0.8)  # how much fuller the side facing the baby is
VELCRO_THICKNESS = model.param("velcro_thickness", 1.0, min=0.5, max=3, unit="mm")

# Folded (the video): the arms pressed together, an opening behind the back bend
FOLDED_LENGTH = model.param("folded_length", 380.0, min=200, max=600, unit="mm")  # centreline, ends to back
PRESS = model.param("press", 6.0, min=0, max=30, unit="mm")  # how far the arms press into each other
OPENING_WIDTH = model.param("opening_width", 101.6, min=0, max=200, unit="mm")  # 4 in, the teardrop's widest

# Open (the sketch): a horseshoe
HALF_WIDTH = model.param("half_width", 308.5, min=150, max=500, unit="mm")  # centreline, side to side: 30 in overall
HALF_DEPTH = model.param("half_depth", 248.0, min=150, max=500, unit="mm")  # centreline, front to back: 22 in overall
SWEEP = model.param("sweep", 250.0, min=180, max=300, unit="deg")  # how far round the tube goes

HALF_STATIONS = 16  # one half, end to back centre; the other half is its mirror image

# The cross-section, a rounded triangle: a flat bottom panel (where the velcro goes), then a curve
# up the sides and over a narrower top. Points in (u across, v up), width 1 at the widest.
# One smooth closed curve (a loft needs one edge per section); the closely spaced points on the
# bottom hold it flat there.
BOTTOM = [(-0.36 + 0.06 * i, 0.0) for i in range(13)]
SIDE = [(0.45, 0.04), (0.50, 0.22), (0.44, 0.50), (0.28, 0.80), (0.0, 1.0)]


def unit_section(aspect, bulge=0.0):
    """+u faces into the U, towards the baby: that side is widened by `bulge`."""
    right = [(u, v * aspect) for u, v in SIDE]
    left = [(-u, v) for u, v in reversed(right[:-1])]
    points = [(u * (1 + bulge) if u > 0 else u, v) for u, v in BOTTOM + right + left]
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
    return section_scale(circumference_at(s)) * 0.5 * (1 + INNER_BULGE)


def open_path():
    """Half the horseshoe's centreline, from its end to the back centre on the YZ plane."""
    start = 90 - SWEEP / 2
    return bd.EllipticalCenterArc((0, 0), HALF_WIDTH, HALF_DEPTH, start, arc_size=90 - start)


def folded_path():
    """Half the folded centreline: the arm runs back from its end, pressed against the other one,
    curving gently out to open the teardrop, then round the back. Few points: a fat tube creases
    where its centreline turns sharply."""
    x_arm = inner_reach(0) - PRESS
    x_open = inner_reach(0.38) + OPENING_WIDTH / 2
    length = FOLDED_LENGTH
    return bd.Spline((x_arm, 0), (x_open, 0.50 * length), (0, length), tangents=[(0, 1), (-1, 0)])


def frame(path, s):
    """The centreline point at s in [0, 0.5], its tangent, and the inward normal."""
    t = min(max(s / 0.5, 0.0), 1.0)
    point = path @ t
    tangent = (path % t).normalized()
    inward = bd.Vector(-tangent.Y, tangent.X, 0)
    return point, tangent, inward


def section(path, s, scale=1.0, push=0.0):
    """The cross-section at s; for a rounded end, shrunk about its centre and pushed past the end."""
    point, tangent, inward = frame(path, s)
    face = bd.make_face(unit_section(ASPECT, INNER_BULGE).scale(section_scale(circumference_at(s))))
    centre = face.center()
    face = bd.Pos(centre) * bd.scale(bd.Pos(-centre) * face, scale) if scale != 1.0 else face
    plane = bd.Plane(origin=point + tangent * push, x_dir=inward, z_dir=tangent)
    return plane * face


# A rounded end: sections shrinking along a quarter circle past each end of the tube.
NOSE = [math.radians(a) for a in (35, 60, 78, 88)]


def cushion_body(path):
    """One half of the tube, from its rounded end to the back centre, sitting on the floor."""
    end_radius = section_scale(circumference_at(0)) / 2
    start_cap = [section(path, 0, math.cos(a), -end_radius * math.sin(a)) for a in reversed(NOSE)]
    # One half, from its rounded end to the back centre (s = 0.5, whose section lies in the YZ plane),
    # mirrored across that plane: the two halves are exact mirror images, joined at the back centre.
    stations = [section(path, 0.5 * i / HALF_STATIONS) for i in range(HALF_STATIONS + 1)]
    half = bd.loft(start_cap + stations)
    floor = bd.Pos(0, 0, -half.bounding_box().min.Z)  # the spline sections dip a little: sit it on the floor
    return floor * half


# The velcro covers the flat bottom panel: the tube's outline just above the floor.
FLAT_BOTTOM = 1.0


def velcro_body(half):
    """Velcro over the whole underside, edge to edge and end to end, 1 mm thick. Traced on one
    half and mirrored: folded, the arms press into each other and one outline would cross itself."""
    footprint = bd.section(half, bd.Plane.XY.offset(FLAT_BOTTOM)).faces()
    strip = bd.extrude(bd.Pos(0, 0, -FLAT_BOTTOM) * footprint, amount=VELCRO_THICKNESS, dir=(0, 0, -1))
    return strip + strip.mirror(bd.Plane.YZ)


def rocker(path, label):
    half = cushion_body(path)
    cushion = half + half.mirror(bd.Plane.YZ)
    cushion.label = "cushion"
    cushion.color = "#f2f2f2"
    velcro = velcro_body(half)
    velcro.label = "velcro_lining"
    velcro.color = "#3b6fd8"
    return bd.Compound(label=label, children=[cushion, velcro])


@model
def baby_rocker():
    return rocker(folded_path(), "baby_rocker")


@model
def baby_rocker_open():
    return rocker(open_path(), "baby_rocker_open")


if __name__ == "__main__":
    baby_rocker()
    baby_rocker_open()
