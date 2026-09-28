"""Steady-state thermal screening, not layout-resolved FEM or qualification.

Run from the repository root: python simulations/thermal.py
See simulations/thermal.md for sources, assumptions, and limitations.
"""

import argparse
import csv
from dataclasses import asdict, dataclass
import itertools
import json
import math
from pathlib import Path

SIGMA = 5.670374419e-8  # W / (m^2 K^4)
ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Geometry:
    length: float = 0.110
    width: float = 0.080
    height: float = 0.045
    board_length: float = 0.085
    board_width: float = 0.040

    @property
    def shell_area(self):
        return 2 * (self.length * self.width + self.length * self.height
                    + self.width * self.height)

    @property
    def board_area(self):
        return 2 * self.board_length * self.board_width

    @property
    def solar_area(self):
        # Maximum projected area of a rectangular box over incident directions.
        return math.sqrt((self.length * self.width) ** 2
                         + (self.length * self.height) ** 2
                         + (self.width * self.height) ** 2)


@dataclass(frozen=True)
class Electrical:
    name: str
    efficiency: float
    diode_drop: float
    source_ohm: float
    input_cap_f: float
    c1_lf_esr: float


@dataclass(frozen=True)
class Cooling:
    name: str
    wall_m: float
    abs_k: float
    h_inside: float
    h_outside: float
    emissivity: float
    board_area_fraction: float
    rear_blocked: bool
    u1_local_k_w: float
    u3_local_k_w: float
    c1_local_k_w: float
    c9_local_k_w: float
    hotspot_k_w: float


# These are engineering sensitivity endpoints, not measured enclosure properties.
ELECTRICAL = (
    Electrical("lower-loss", 0.90, 0.7, 0.5, 120e-6, 0.22),
    Electrical("higher-loss", 0.80, 1.1, 3.0, 80e-6, 0.80),
)
COOLING = (
    Cooling("better-cooling", .002, .25, 5, 8, .95, 1.0, False,
            16, 35, 40, 60, 0),
    Cooling("poorer-cooling", .003, .18, 2, 3, .85, .65, True,
            45, 70, 100, 150, 5),
)
INPUTS = tuple((v, hz) for v in (20, 24, 30) for hz in (50, 60)) + (
    (20, 0), (24, 0), (40, 0),
)
# name, irradiance W/m^2, effective absorption, fraction deposited inside
SUN = (("shade", 0, 0, 0),) + tuple(
    ("sun: opaque" if inside == 0 else "sun: internal absorption", 1000, absorption, inside)
    for absorption, inside in itertools.product((.3, .9), (0, .5))
)
EXPOSURES = ("shade", "sun: opaque", "sun: internal absorption")
GEOMETRY = Geometry()


def radiation(area, emissivity, hot_c, cold_c):
    return area * emissivity * SIGMA * ((hot_c + 273.15) ** 4
                                       - (cold_c + 273.15) ** 4)


def temperature_for_heat(cold_c, heat_w, area, emissivity, conductance):
    """Invert monotonic radiation + linear convection by bisection."""
    if heat_w < 0 or area <= 0 or conductance <= 0:
        raise ValueError("Heat must be nonnegative; area and conductance positive")
    low, high = cold_c, cold_c + 500
    for _ in range(70):
        mid = (low + high) / 2
        heat = radiation(area, emissivity, mid, cold_c) + conductance * (mid - cold_c)
        if heat < heat_w:
            low = mid
        else:
            high = mid
    if high >= cold_c + 499:
        raise ValueError("Temperature exceeds the screening model range")
    return (low + high) / 2


def reservoir(voltage, hz, power_w, electrical, samples_per_cycle=1000):
    """Bridge + reservoir supplying constant average buck input power.

    Backward Euler with analytic positive-root solution, 30 rectified cycles;
    retain the last 10. This is steady state, not an inrush/startup simulation.
    Source resistance is outside the enclosure. ESR heat is added separately;
    ESR voltage drop and high-frequency buck currents are not integrated here.
    """
    if power_w < 0 or voltage <= 0 or hz < 0 or samples_per_cycle < 100:
        raise ValueError("Invalid supply, load, or integration resolution")
    drop = 2 * electrical.diode_drop
    resistance = electrical.source_ohm
    if hz == 0:
        source = voltage - drop
        discriminant = source * source - 4 * resistance * power_w
        if discriminant <= 0:
            raise ValueError("DC source cannot sustain requested power")
        bus = (source + math.sqrt(discriminant)) / 2
        current = power_w / bus
        return dict(bus_min_v=bus, bus_mean_v=bus, bridge_mean_a=current,
                    c1_lf_rms_a=0.0)

    peak = math.sqrt(2) * voltage
    dt = 1 / (2 * hz * samples_per_cycle)
    g_cap = electrical.input_cap_f / dt
    bus = peak - drop
    bus_sum = bridge_sum = cap_square_sum = 0.0
    bus_min = bus
    count = 0
    for step in range(30 * samples_per_cycle):
        source = max(0.0, peak * abs(math.sin(math.pi * step / samples_per_cycle)) - drop)
        discriminant = bus * bus - 4 * power_w / g_cap
        if discriminant <= 0:
            raise ValueError("Reservoir collapses at requested power")
        off_voltage = (bus + math.sqrt(discriminant)) / 2
        if source > off_voltage:
            a = g_cap + 1 / resistance
            b = g_cap * bus + source / resistance
            discriminant = b * b - 4 * a * power_w
            if discriminant <= 0:
                raise ValueError("AC source cannot sustain requested power")
            bus = (b + math.sqrt(discriminant)) / (2 * a)
            bridge_current = max(0.0, (source - bus) / resistance)
        else:
            bus = off_voltage
            bridge_current = 0.0
        if step >= 20 * samples_per_cycle:
            count += 1
            bus_sum += bus
            bridge_sum += bridge_current
            cap_square_sum += (bridge_current - power_w / bus) ** 2
            bus_min = min(bus_min, bus)
    if bus_min < 9.5:
        raise ValueError("Input falls below UVLO; constant-power assumption invalid")
    return dict(bus_min_v=bus_min, bus_mean_v=bus_sum / count,
                bridge_mean_a=bridge_sum / count,
                c1_lf_rms_a=math.sqrt(cap_square_sum / count))


def power_budget(esp_a, relays_on, voltage, hz, electrical, external_a=.025):
    """All ESP32 power becomes heat; externally exported 3.3 V power does not."""
    if not 0 <= esp_a <= .345 or not 0 <= external_a <= .025:
        raise ValueError("Use ESP32 0-345 mA and external load 0-25 mA")
    if type(relays_on) is not int or relays_on not in (0, 1, 2):
        raise ValueError("Use 0, 1, or 2 energized relays")
    misc_33_a = .005  # status LED, pull-ups and other small 3.3 V loads
    ldo_ground_a = 33e-6
    coil_a = .030 * relays_on
    leds_5_a = .003 + .003 * relays_on
    ldo_a = esp_a + misc_33_a + external_a
    output_a = ldo_a + ldo_ground_a + coil_a + leds_5_a
    output_w = 5 * output_a
    converter_input_w = output_w / electrical.efficiency
    input_stats = reservoir(voltage, hz, converter_input_w, electrical)
    duty = 5 / input_stats["bus_mean_v"]
    delta_i = 5 * (1 - duty) / (47e-6 * 303e3)
    # Conservatively place all switching-frequency input ripple in C1, despite C2/C3.
    c1_hf_square = output_a ** 2 * duty * (1 - duty) + duty * delta_i ** 2 / 12
    c1_w = (input_stats["c1_lf_rms_a"] ** 2 * electrical.c1_lf_esr
            + c1_hf_square * .11)
    c9_w = delta_i ** 2 / 12 * .15  # all triangular output ripple assigned to C9
    losses = {
        "ESP32": 3.3 * esp_a,
        "U3_LDO": 1.7 * ldo_a + 5 * ldo_ground_a,
        "3V3_misc": 3.3 * misc_33_a,
        "relay_coil": 5 * coil_a,
        "5V_indicators": 5 * leds_5_a,
        "buck_stage_including_L1_C9": converter_input_w - output_w,
        "bridge": 2 * electrical.diode_drop * input_stats["bridge_mean_a"],
        "C1": c1_w,
        "input_misc_allowance": .020,
    }
    return dict(**input_stats, heat_w=sum(losses.values()), losses_w=losses,
                exported_w=3.3 * external_a, converter_input_w=converter_input_w,
                c9_self_heat_w=c9_w, output_a=output_a)


def thermal_state(heat_w, ambient_c, cooling, irradiance=0, absorption=0,
                  solar_inside_fraction=0, geometry=GEOMETRY):
    """PCB -> air/radiation -> inner wall -> outer wall -> ambient.

    No cooling credit for the M8 membrane vent, leads, or mounting screws.
    Air is eliminated algebraically from its two convection paths. Uniform
    temperatures are proxies, not a spatial heat map or ESP32 die prediction.
    """
    if heat_w < 0 or irradiance < 0 or not -20 <= ambient_c <= 60:
        raise ValueError("Invalid heat, solar flux, or ambient (-20 to 60 C)")
    if not 0 <= absorption <= 1 or not 0 <= solar_inside_fraction <= 1:
        raise ValueError("Solar fractions must be between zero and one")
    outside_area = geometry.shell_area
    if cooling.rear_blocked:
        outside_area -= geometry.length * geometry.width
    l, w, h = (geometry.length - 2 * cooling.wall_m,
               geometry.width - 2 * cooling.wall_m,
               geometry.height - 2 * cooling.wall_m)
    inside_area = 2 * (l * w + l * h + w * h)
    board_area = geometry.board_area * cooling.board_area_fraction
    solar_w = irradiance * geometry.solar_area * absorption
    inside_heat = heat_w + solar_w * solar_inside_fraction
    shell_outer = temperature_for_heat(
        ambient_c, heat_w + solar_w, outside_area, cooling.emissivity,
        cooling.h_outside * outside_area,
    )
    wall_r = cooling.wall_m / (cooling.abs_k * inside_area)
    shell_inner = shell_outer + inside_heat * wall_r
    g_board_air = cooling.h_inside * board_area
    g_air_shell = cooling.h_inside * inside_area
    g_convection = g_board_air * g_air_shell / (g_board_air + g_air_shell)
    # Gray surfaces, PCB enclosed by the larger shell, view factor approximated as 1.
    effective_e = 1 / (1 / cooling.emissivity
                       + board_area / inside_area * (1 / cooling.emissivity - 1))
    board = temperature_for_heat(shell_inner, inside_heat, board_area,
                                 effective_e, g_convection)
    air = (g_board_air * board + g_air_shell * shell_inner) / (g_board_air + g_air_shell)
    outside_loss = (radiation(outside_area, cooling.emissivity, shell_outer, ambient_c)
                    + cooling.h_outside * outside_area * (shell_outer - ambient_c))
    inside_loss = (radiation(board_area, effective_e, board, shell_inner)
                   + g_convection * (board - shell_inner))
    return dict(board_c=board, cavity_air_c=air, shell_outer_c=shell_outer,
                shell_inner_c=shell_inner, solar_w=solar_w,
                balance_error_w=max(abs(outside_loss - heat_w - solar_w),
                                    abs(inside_loss - inside_heat)))


def run_sweep(ambient_c, currents, external_a):
    rows = []
    for esp_a, relay, (voltage, hz), electrical in itertools.product(
            currents, (0, 1, 2), INPUTS, ELECTRICAL):
        budget = power_budget(esp_a, relay, voltage, hz, electrical, external_a)
        for cooling, (exposure, flux, alpha, fraction) in itertools.product(COOLING, SUN):
            state = thermal_state(budget["heat_w"], ambient_c, cooling, flux, alpha, fraction)
            board = state["board_c"]
            hotspot = budget["heat_w"] * cooling.hotspot_k_w
            losses = budget["losses_w"]
            row = dict(esp_ma=esp_a * 1000, relays_on=relay,
                       input=f"{voltage} VAC {hz} Hz" if hz else f"{voltage} VDC",
                       electrical=electrical.name, cooling=cooling.name,
                       exposure=exposure, irradiance_w_m2=flux,
                       absorption=alpha, solar_inside_fraction=fraction,
                       ambient_c=ambient_c, external_ma=external_a * 1000,
                       **budget, **state,
                       u3_junction_c=board + losses["U3_LDO"] * cooling.u3_local_k_w,
                       # Assign ALL converter losses to U1 for its conservative local estimate.
                       u1_junction_upper_c=(board + losses["buck_stage_including_L1_C9"]
                                            * cooling.u1_local_k_w),
                       c1_screen_c=board + hotspot + losses["C1"] * cooling.c1_local_k_w,
                       c9_screen_c=board + hotspot + budget["c9_self_heat_w"] * cooling.c9_local_k_w)
            # No semiconductor shutdown or material-property changes are simulated.
            row["u3_over_125"] = row["u3_junction_c"] > 125
            row["caps_over_70"] = max(row["c1_screen_c"], row["c9_screen_c"]) > 70
            rows.append(row)
    return rows


def interval(rows, key, digits=0):
    return f"{min(r[key] for r in rows):.{digits}f}-{max(r[key] for r in rows):.{digits}f}"


def report(rows):
    lines = ["# FieldNode R2 thermal screening", "",
             "AG110X80X45T, nominal 110 x 80 x 45 mm; M8x1.25-10 membrane vent.",
             f"Outside ambient: {rows[0]['ambient_c']:g} C. External 3.3 V load: "
             f"{rows[0]['external_ma']:g} mA, dissipated outside the box.", "",
             "**Uncalibrated steady-state sensitivity model, not FEM or a hardware pass.**",
             "Ranges are assumption envelopes, not confidence intervals or guaranteed bounds.",
             "Direct sun includes uncertain enclosure color and internal solar absorption.",
             "Values above operating limits mean the assumptions predict a problem;",
             "they are not predictions of operation after thermal shutdown.", "",
             "## Both relays continuously energized", "",
             "All nine AC/DC inputs and both electrical/cooling endpoints are included.",
             "ESP32 current is a sustained average; 345 mA is a continuous-TX stress case.", "",
             "| ESP32 mA | Exposure | Heat W | Cavity air C | PCB proxy C | U3 junction C | C1 screen C | C9 screen C |",
             "| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for current in sorted({r["esp_ma"] for r in rows}):
        for exposure in EXPOSURES:
            group = [r for r in rows if r["esp_ma"] == current and r["relays_on"] == 2
                     and r["exposure"] == exposure]
            lines.append(f"| {current:g} | {exposure} | " + " | ".join(
                interval(group, key, digits) for key, digits in (
                    ("heat_w", 2), ("cavity_air_c", 0), ("board_c", 0),
                    ("u3_junction_c", 0), ("c1_screen_c", 0), ("c9_screen_c", 0))) + " |")
    lines += ["", "## Heat budget with both relays energized", "",
              "| ESP32 mA | ESP32 W | U3 W | Coil W | Buck stage W | Bridge W | C1 W |",
              "| ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for current in sorted({r["esp_ma"] for r in rows}):
        group = [r["losses_w"] for r in rows if r["esp_ma"] == current and r["relays_on"] == 2]
        lines.append(f"| {current:g} | " + " | ".join(interval(group, key, 3) for key in (
            "ESP32", "U3_LDO", "relay_coil", "buck_stage_including_L1_C9", "bridge", "C1")) + " |")
    shade = [r for r in rows if r["exposure"] == "shade"]
    lines += ["", "## Checks and limits", "",
              f"- Cases: {len(rows)}. Worst energy-balance residual: "
              f"{max(r['balance_error_w'] for r in rows):.2e} W.",
              f"- Rectified-bus minimum across load cases: {min(r['bus_min_v'] for r in rows):.2f} V.",
              f"- C1 low-frequency RMS current: up to {max(r['c1_lf_rms_a'] for r in rows):.3f} A.",
              "- C1/C9: 60 C preferred, 70 C acceptance ceiling (SOW). Screen values",
              "  include an assumed local-hotspot and self-heating allowance, not measured core temperatures.",
              "- U3: 125 C recommended junction maximum. U1: 150 C junction maximum.",
              f"- U1 all-converter-loss junction estimate in shade: {interval(shade, 'u1_junction_upper_c')} C.",
              "- ESP32 module: 85 C local ambient rating, not a die-temperature limit.",
              "  Relay: 70 C local ambient maximum. Average cavity air cannot rule out local hot spots.",
              "- Enclosure material temperature rating and lid optical properties are unknown.", "",
              "## Interpretation", "",
              "- Shade the box. A pressure-equalization membrane is not a cooling vent.",
              "- Measure actual average Wi-Fi current before treating a load scenario as representative.",
              "- Where capacitor ranges cross 60/70 C, there is insufficient evidence to clear the design.",
              "- If high sustained loads are required, evaluate a 3.3 V buck replacement for U3",
              "  and a defined heat path to the enclosure; the present simulation does not qualify either change.",
              "- Confirm enclosure dimensions, wall thickness, color/lid transparency, clearance and mounting.",
              "  Calibrate with a hot-ambient enclosed-board soak before claiming thermal safety or service life.", "",
              "See simulations/thermal.md for equations, all parameter assumptions, and sources.", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ambient", type=float, default=40, help="Outside ambient C (-20 to 60)")
    parser.add_argument("--esp-ma", type=float, nargs="+", default=[50, 100, 200, 345],
                        help="Sustained average ESP32 currents, mA (0 to 345)")
    parser.add_argument("--external-ma", type=float, default=25, help="External 3.3 V load (0 to 25 mA)")
    parser.add_argument("--output", type=Path, default=ROOT / "out/thermal")
    args = parser.parse_args()
    if (not math.isfinite(args.ambient) or not -20 <= args.ambient <= 60
            or not math.isfinite(args.external_ma) or not 0 <= args.external_ma <= 25
            or any(not math.isfinite(i) or not 0 <= i <= 345 for i in args.esp_ma)):
        parser.error("Use ambient -20..60 C, ESP32 0..345 mA, external load 0..25 mA")
    rows = run_sweep(args.ambient, sorted(set(i / 1000 for i in args.esp_ma)), args.external_ma / 1000)
    text = report(rows)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "report.md").write_text(text)
    (args.output / "results.json").write_text(json.dumps({
        "geometry_m": asdict(GEOMETRY), "electrical_endpoints": [asdict(e) for e in ELECTRICAL],
        "cooling_endpoints": [asdict(c) for c in COOLING], "cases": rows,
    }, indent=2) + "\n")
    fields = [key for key in rows[0] if key != "losses_w"]
    with (args.output / "cases.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    print(text)
    print(f"Reports: {args.output}")


if __name__ == "__main__":
    main()
