"""Baby pillow rocker, from the hand sketch (three pages, dimensions in inches).

A stuffed fabric tube bent into a horseshoe the baby lies inside: thickest at the back
(26 in around, ~8 in tall), about 21 in around along the sides, tapering to ~5.5 in ends.
Its cross-section is a rounded triangle on a flat bottom panel, fuller on the side facing
the baby. The two halves are mirror images, joined at the back centre. Velcro (1 mm thick)
covers the whole underside.

Units are millimetres (1 in = 25.4 mm). The tube is the sewn cover's outside shape.
"""

import math

import build123d as bd
from cad import model

IN = 25.4

HALF_WIDTH = model.param("half_width", 308.5, min=150, max=500, unit="mm")  # centreline, side to side: 30 in overall
HALF_DEPTH = model.param("half_depth", 248.0, min=150, max=500, unit="mm")  # centreline, front to back: 22 in overall
SWEEP = model.param("sweep", 250.0, min=180, max=300, unit="deg")  # how far round the tube goes
BACK_CIRCUMFERENCE = model.param("back_circumference", 660.4, min=300, max=900, unit="mm")  # 26 in
END_DIAMETER = model.param("end_diameter", 139.7, min=60, max=250, unit="mm")  # 5.5 in
ASPECT = model.param("aspect", 1.03, min=0.6, max=1.3)  # section height / width
INNER_BULGE = model.param("inner_bulge", 0.35, min=0, max=0.8)  # how much fuller the side facing the baby is
VELCRO_THICKNESS = model.param("velcro_thickness", 1.0, min=0.5, max=3, unit="mm")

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
    """Around the tube at s in [0, 1] along it: the back at 0.5, the ends at 0 and 1."""
    end_circ = END_DIAMETER * math.pi
    return end_circ + (BACK_CIRCUMFERENCE - end_circ) * math.sin(math.pi * s) ** 2


def angle_at(s):
    """The horseshoe opens towards -Y; its back is at +Y (90 degrees)."""
    start = 90 - SWEEP / 2
    return math.radians(start + SWEEP * s)


def frame(s):
    """The centreline point at s, its tangent, and the inward normal (the horseshoe is an oval)."""
    theta = angle_at(s)
    point = bd.Vector(HALF_WIDTH * math.cos(theta), HALF_DEPTH * math.sin(theta), 0)
    tangent = bd.Vector(-HALF_WIDTH * math.sin(theta), HALF_DEPTH * math.cos(theta), 0).normalized()
    inward = bd.Vector(-tangent.Y, tangent.X, 0)
    return point, tangent, inward


def section(s, scale=1.0, push=0.0):
    """The cross-section at s; for a rounded end, shrunk about its centre and pushed past the end."""
    point, tangent, inward = frame(s)
    face = bd.make_face(unit_section(ASPECT, INNER_BULGE).scale(section_scale(circumference_at(s))))
    centre = face.center()
    face = bd.Pos(centre) * bd.scale(bd.Pos(-centre) * face, scale) if scale != 1.0 else face
    plane = bd.Plane(origin=point + tangent * push, x_dir=inward, z_dir=tangent)
    return plane * face


# A rounded end: sections shrinking along a quarter circle past each end of the tube.
NOSE = [math.radians(a) for a in (35, 60, 78, 88)]


def cushion_body():
    end_radius = section_scale(circumference_at(0)) / 2
    start_cap = [section(0, math.cos(a), -end_radius * math.sin(a)) for a in reversed(NOSE)]
    # One half, from its rounded end to the back centre (s = 0.5, whose section lies in the YZ plane),
    # mirrored across that plane: the two halves are exact mirror images, folded at the back centre.
    stations = [section(0.5 * i / HALF_STATIONS) for i in range(HALF_STATIONS + 1)]
    half = bd.loft(start_cap + stations)
    tube = half + half.mirror(bd.Plane.YZ)
    return bd.Pos(0, 0, -tube.bounding_box().min.Z) * tube  # the spline sections dip a little: sit it on the floor


# The velcro covers the flat bottom panel: the tube's outline just above the floor.
FLAT_BOTTOM = 1.0


def velcro_body(cushion):
    """Velcro over the whole underside, edge to edge and end to end, 1 mm thick."""
    footprint = bd.section(cushion, bd.Plane.XY.offset(FLAT_BOTTOM)).faces()
    return bd.extrude(bd.Pos(0, 0, -FLAT_BOTTOM) * footprint, amount=-VELCRO_THICKNESS)


@model
def baby_rocker():
    cushion = cushion_body()
    cushion.label = "cushion"
    cushion.color = "#f2f2f2"
    velcro = velcro_body(cushion)
    velcro.label = "velcro_lining"
    velcro.color = "#3b6fd8"
    return bd.Compound(label="baby_rocker", children=[cushion, velcro])


if __name__ == "__main__":
    baby_rocker()
