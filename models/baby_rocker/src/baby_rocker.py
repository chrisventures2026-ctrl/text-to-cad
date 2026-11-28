"""Baby pillow rocker, from the hand sketch (three pages, dimensions in inches).

A stuffed fabric tube bent into a horseshoe the baby lies inside: thickest at the back
(26 in around, ~8 in tall), about 21 in around along the sides, tapering to ~5.5 in ends.
Its cross-section is a rounded triangle, wide and flat on the bottom. A velcro lining
(2-3 in wide, 1 mm thick) runs under the outer bottom, and a velcro strap ties the two ends.

Units are millimetres (1 in = 25.4 mm). The tube is the sewn cover's outside shape.
"""

import math

import build123d as bd
from cad import model

IN = 25.4

HALF_WIDTH = model.param("half_width", 305.0, min=150, max=500, unit="mm")  # centreline, side to side: 30 in overall
HALF_DEPTH = model.param("half_depth", 248.0, min=150, max=500, unit="mm")  # centreline, front to back: 22 in overall
SWEEP = model.param("sweep", 250.0, min=180, max=300, unit="deg")  # how far round the tube goes
BACK_CIRCUMFERENCE = model.param("back_circumference", 660.4, min=300, max=900, unit="mm")  # 26 in
END_DIAMETER = model.param("end_diameter", 139.7, min=60, max=250, unit="mm")  # 5.5 in
ASPECT = model.param("aspect", 0.95, min=0.6, max=1.3)  # section height / width
VELCRO_WIDTH = model.param("velcro_width", 63.5, min=50.8, max=76.2, unit="mm")  # 2-3 in
VELCRO_THICKNESS = model.param("velcro_thickness", 1.0, min=0.5, max=3, unit="mm")
STRAP_WIDTH = model.param("strap_width", 50.8, min=20, max=80, unit="mm")  # 2 in
STRAP_THICKNESS = model.param("strap_thickness", 3.0, min=1, max=6, unit="mm")

STATIONS = 12

# The cross-section, a rounded triangle: wide and flat on the bottom, narrowing to the top.
# Half-profile in (u across, v up), width 1 at the widest; mirrored for the other side.
HALF_PROFILE = [(0.0, 0.0), (0.40, 0.03), (0.50, 0.22), (0.44, 0.50), (0.28, 0.80), (0.0, 1.0)]


def unit_section(aspect):
    right = [(u, v * aspect) for u, v in HALF_PROFILE]
    left = [(-u, v) for u, v in reversed(right[1:-1])]
    return bd.Spline(*(right + left), periodic=True)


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
    face = bd.make_face(unit_section(ASPECT).scale(section_scale(circumference_at(s))))
    centre = face.center()
    face = bd.Pos(centre) * bd.scale(bd.Pos(-centre) * face, scale) if scale != 1.0 else face
    plane = bd.Plane(origin=point + tangent * push, x_dir=inward, z_dir=tangent)
    return plane * face


# A rounded end: sections shrinking along a quarter circle past each end of the tube.
NOSE = [math.radians(a) for a in (35, 60, 78, 88)]


def cushion_body():
    end_radius = section_scale(circumference_at(0)) / 2
    start_cap = [section(0, math.cos(a), -end_radius * math.sin(a)) for a in reversed(NOSE)]
    stations = [section(i / STATIONS) for i in range(STATIONS + 1)]
    end_cap = [section(1, math.cos(a), end_radius * math.sin(a)) for a in NOSE]
    tube = bd.loft(start_cap + stations + end_cap)
    return bd.Pos(0, 0, -tube.bounding_box().min.Z) * tube  # the spline sections dip a little: sit it on the floor


def velcro_body():
    """A strip under the tube's bottom, along its outer side, from end to end."""
    path = bd.Spline(*[frame(0.03 + 0.94 * i / 24)[0] for i in range(25)])
    point, tangent, inward = frame(0.03)
    profile = bd.Plane(origin=path @ 0, x_dir=inward, z_dir=path % 0) * bd.Rectangle(VELCRO_WIDTH, VELCRO_THICKNESS)
    return bd.Pos(0, 0, -VELCRO_THICKNESS / 2) * bd.sweep(profile, path=path)


def strap_body():
    """The strap that ties the two ends, passing through both at mid-height."""
    pa, pb = frame(0.0)[0], frame(1.0)[0]
    span = (pa - pb).length + END_DIAMETER * 0.5
    height = section_scale(circumference_at(0.0)) * ASPECT * 0.5
    return bd.Pos((pa + pb) / 2 + bd.Vector(0, 0, height)) * bd.Box(span, STRAP_THICKNESS, STRAP_WIDTH)


@model
def baby_rocker():
    cushion = cushion_body()
    cushion.label = "cushion"
    cushion.color = "#f2f2f2"
    velcro = velcro_body()
    velcro.label = "velcro_lining"
    velcro.color = "#3b6fd8"
    strap = strap_body()
    strap.label = "strap"
    strap.color = "#d64545"
    return bd.Compound(label="baby_rocker", children=[cushion, velcro, strap])


if __name__ == "__main__":
    baby_rocker()
