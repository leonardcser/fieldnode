#!/usr/bin/env python3
"""Generate the project-local Rubycon 100ZLJ100M12.5X16 STEP model.

Rubycon controls the 12.5 mm body diameter, 16 mm body length, 5 mm lead
pitch, and 0.8 mm lead diameter. The smooth rolled-edge profile and 30 degree
polarity stripe reproduce the exact-part Component Search Engine model. The
recessed bung, negative marks, and pressure vent follow exact-part LCSC photos;
Rubycon does not publish tolerances for those cosmetic features.
"""

from pathlib import Path
import re
import sys

import cadquery as cq

BODY_DIAMETER = 12.5
BODY_LENGTH = 16.0
LEAD_PITCH = 5.0
LEAD_DIAMETER = 0.8
BODY_CENTER_X = LEAD_PITCH / 2
ROLLED_EDGE_RADIUS = 1.0


def revolved_sleeve() -> cq.Workplane:
    """Recreate the exact-part model's smooth, one-millimeter edge roll-ins."""
    radius = BODY_DIAMETER / 2
    end_radius = radius - ROLLED_EDGE_RADIUS
    diagonal = 2**-0.5
    shape = (
        cq.Workplane("XZ")
        .moveTo(0, 0)
        .lineTo(end_radius, 0)
        .threePointArc(
            (end_radius + diagonal, ROLLED_EDGE_RADIUS * (1 - diagonal)),
            (radius, ROLLED_EDGE_RADIUS),
        )
        .lineTo(radius, BODY_LENGTH - ROLLED_EDGE_RADIUS)
        .threePointArc(
            (
                end_radius + diagonal,
                BODY_LENGTH - ROLLED_EDGE_RADIUS + diagonal,
            ),
            (end_radius, BODY_LENGTH),
        )
        .lineTo(0, BODY_LENGTH)
        .close()
        .revolve(360, (0, 0), (0, 1))
        .translate((BODY_CENTER_X, 0, 0))
    )

    top_recess = (
        cq.Workplane("XY")
        .center(BODY_CENTER_X, 0)
        .circle(5.08)
        .extrude(0.35)
        .translate((0, 0, 15.72))
    )
    bottom_recess = (
        cq.Workplane("XY")
        .center(BODY_CENTER_X, 0)
        .circle(4.45)
        .extrude(0.38)
        .translate((0, 0, -0.08))
    )
    return shape.cut(top_recess.union(bottom_recess))


def angular_wedge(angle: float, z_min: float, z_max: float) -> cq.Workplane:
    wedge = (
        cq.Workplane("XZ")
        .moveTo(0, z_min)
        .lineTo(7, z_min)
        .lineTo(7, z_max)
        .lineTo(0, z_max)
        .close()
        .revolve(angle, (0, 0), (0, 1))
        .rotate((0, 0, 0), (0, 0, 1), -angle / 2)
    )
    return wedge.translate((BODY_CENTER_X, 0, 0))


def curved_negative_mark(z_center: float) -> cq.Workplane:
    outer = (
        cq.Workplane("XZ")
        .moveTo(6.235, z_center - 0.48)
        .lineTo(6.255, z_center - 0.48)
        .lineTo(6.255, z_center + 0.48)
        .lineTo(6.235, z_center + 0.48)
        .close()
        .revolve(20, (0, 0), (0, 1))
        .rotate((0, 0, 0), (0, 0, 1), -10)
    )
    inner = (
        cq.Workplane("XZ")
        .moveTo(6.23, z_center - 0.27)
        .lineTo(6.26, z_center - 0.27)
        .lineTo(6.26, z_center + 0.27)
        .lineTo(6.23, z_center + 0.27)
        .close()
        .revolve(15, (0, 0), (0, 1))
        .rotate((0, 0, 0), (0, 0, 1), -7.5)
    )
    return outer.cut(inner).translate((BODY_CENTER_X, 0, 0))


def cylinder(radius: float, z_min: float, z_max: float, x: float) -> cq.Workplane:
    return (
        cq.Workplane("XY")
        .center(x, 0)
        .circle(radius)
        .extrude(z_max - z_min)
        .translate((0, 0, z_min))
    )


def build_model() -> cq.Assembly:
    sleeve = revolved_sleeve()
    stripe_wedge = angular_wedge(30, -0.1, BODY_LENGTH + 0.1)
    stripe = sleeve.intersect(stripe_wedge)
    black_sleeve = sleeve.cut(stripe_wedge)

    bung = cylinder(4.40, 0.14, 0.30, BODY_CENTER_X)
    for x in (0, LEAD_PITCH):
        bung = bung.cut(cylinder(0.46, 0.10, 0.34, x))

    top_disk = cylinder(5.02, 15.78, 15.96, BODY_CENTER_X)
    vent_slots = None
    for angle in (0, 120, 240):
        slot = (
            cq.Workplane("XY")
            .box(3.7, 0.16, 0.10)
            .translate((BODY_CENTER_X + 1.90, 0, 15.94))
            .rotate((BODY_CENTER_X, 0, 0), (BODY_CENTER_X, 0, 1), angle)
        )
        vent_slots = slot if vent_slots is None else vent_slots.union(slot)
    top_metal = top_disk.cut(vent_slots)
    vent_recess = top_disk.intersect(vent_slots).translate((0, 0, -0.035))

    # The datasheet specifies minimum, unequal untrimmed lead lengths.
    lead_positive = cylinder(LEAD_DIAMETER / 2, -19.0, 0.23, 0)
    lead_negative = cylinder(LEAD_DIAMETER / 2, -15.0, 0.23, LEAD_PITCH)

    assembly = cq.Assembly(name="Rubycon_100ZLJ100M12_5X16")
    assembly.add(
        black_sleeve,
        name="black_PET_sleeve",
        color=cq.Color(0.045, 0.040, 0.060),
    )
    assembly.add(
        stripe,
        name="negative_polarity_stripe",
        color=cq.Color(0.56, 0.58, 0.64),
    )
    for i, z in enumerate((3.6, 8.0, 12.4), 1):
        assembly.add(
            curved_negative_mark(z),
            name=f"negative_mark_{i}",
            color=cq.Color(0.12, 0.12, 0.16),
        )
    assembly.add(
        bung,
        name="recessed_rubber_bung",
        color=cq.Color(0.08, 0.08, 0.09),
    )
    assembly.add(
        top_metal,
        name="aluminum_top",
        color=cq.Color(0.74, 0.76, 0.78),
    )
    assembly.add(
        vent_recess,
        name="pressure_relief_vent",
        color=cq.Color(0.25, 0.26, 0.28),
    )
    lead_color = cq.Color(0.70, 0.71, 0.72)
    assembly.add(lead_positive, name="positive_lead", color=lead_color)
    assembly.add(lead_negative, name="negative_lead", color=lead_color)
    return assembly


def main() -> None:
    if len(sys.argv) > 2:
        raise SystemExit(f"Usage: {Path(sys.argv[0]).name} [OUTPUT.step]")
    output = (
        Path(sys.argv[1]).resolve()
        if len(sys.argv) == 2
        else Path(__file__).with_name("100ZLJ100M12.5X16.step")
    )
    build_model().export(str(output))
    step_text = output.read_text(encoding="utf-8")
    step_text = re.sub(
        r"(FILE_NAME\('Open CASCADE Shape Model',)'[^']+'",
        r"\1'1970-01-01T00:00:00'",
        step_text,
        count=1,
    )
    output.write_text(
        "\n".join(line.rstrip() for line in step_text.splitlines()) + "\n",
        encoding="utf-8",
    )
    print(output)


if __name__ == "__main__":
    main()
