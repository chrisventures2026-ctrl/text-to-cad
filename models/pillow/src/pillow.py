"""A puffy rectangular pillow, and its print-ready half.

`pillow` is the whole design: a domed cushion above and below a stitched seam flange.
`pillow_half` is what goes to the printer: the top half cut at the seam, so it sits flat on
the bed and needs no supports. Print it twice and glue the halves on two dowel pins.
"""

import math

import build123d as bd
from cad import model

LENGTH = model.param("length", 120.0, min=40, max=250, unit="mm")
WIDTH = model.param("width", 80.0, min=30, max=250, unit="mm")
HEIGHT = model.param("height", 40.0, min=10, max=120, unit="mm")  # total, both halves
PUFF = model.param("puff", 0.3, min=0.1, max=0.45)  # how far the dome rolls in, as a share of the width
CORNER = model.param("corner", 12.0, min=2, max=40, unit="mm")
SEAM_WIDTH = model.param("seam_width", 3.0, min=0, max=10, unit="mm")
SEAM_THICKNESS = model.param("seam_thickness", 2.0, min=0.8, max=6, unit="mm")
DOWEL = model.param("dowel", 4.0, min=2, max=8, unit="mm")  # dowel pin diameter
DOWEL_DEPTH = model.param("dowel_depth", 6.0, min=2, max=15, unit="mm")
DOWEL_CLEARANCE = model.param("dowel_clearance", 0.2, min=0, max=0.6, unit="mm")

SECTIONS = 8


def dome(length, width, height, puff, corner):
    """The top half's cushion: rounded rectangles lofted along a quarter ellipse."""
    roll = puff * width / 2
    faces = []
    for i in range(SECTIONS + 1):
        t = i / SECTIONS
        z = height * math.sin(t * math.pi / 2)
        inset = roll * (1 - math.cos(t * math.pi / 2))
        half_l, half_w = length / 2 - inset, width / 2 - inset
        radius = min(corner, half_l - 0.5, half_w - 0.5)
        faces.append(bd.Plane.XY.offset(z) * bd.RectangleRounded(2 * half_l, 2 * half_w, radius))
    return bd.loft(faces)


def seam_outline():
    """The stitched seam flange's outline, around the cushion at z=0."""
    return bd.RectangleRounded(LENGTH + 2 * SEAM_WIDTH, WIDTH + 2 * SEAM_WIDTH, CORNER + SEAM_WIDTH)


def half_body():
    """The top half, flat on the seam plane: the cushion and its half of the flange."""
    return dome(LENGTH, WIDTH, HEIGHT / 2, PUFF, CORNER) + bd.extrude(seam_outline(), amount=SEAM_THICKNESS / 2)


def dowel_holes():
    x = LENGTH / 2 - CORNER - DOWEL * 2
    radius = (DOWEL + DOWEL_CLEARANCE) / 2
    align = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    # The mouth is on the bed: a 0.4 mm chamfer keeps the first layers' spread out of the bore.
    hole = bd.Cylinder(radius, DOWEL_DEPTH, align=align) + bd.Cone(radius + 0.4, radius, 0.4, align=align)
    return [bd.Pos(sx * x, 0, 0) * hole for sx in (-1, 1)]


@model
def pillow():
    top = half_body()
    body = top + top.mirror(bd.Plane.XY)
    body.label = "pillow"
    body.color = "#d9c7e8"
    return body


@model
def pillow_half():
    body = half_body()
    for hole in dowel_holes():
        body -= hole
    body.label = "pillow_half"
    body.color = "#d9c7e8"
    return body


if __name__ == "__main__":
    pillow()
    pillow_half()
