"""ngspice input reservoir, supply-dip and hold-up screening.

No regulator control-loop model. Interpretation ends at the first UVLO crossing.
See input_hold_up.md for assumptions. Requires ngspice, no Python dependencies.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from dataclasses import asdict, dataclass, replace
import itertools
import json
import math
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
UVLO_FALL = 1.44 * (1 + 1e6 * 1.01 / (187e3 * .999))
UVLO_RISE = 1.55 * (1 + 1e6 * 1.01 / (187e3 * .999))
INPUTS = tuple((v, f) for v in (20, 24, 30) for f in (50, 60)) + (
    (20, 0), (24, 0), (40, 0),
)


@dataclass(frozen=True)
class Corner:
    name: str
    efficiency: float
    diode_v: float
    source_ohm: float
    cap_factor: float
    esr_ohm: float
    ceramic_uf: float


CORNERS = (
    Corner("nominal", .868, .8, 1, 1, .44, 4.4),
    Corner("conservative", .8, 1.1, 3, .8, .8, 2.2),
    Corner("weak-source-stress", .8, 1.1, 10, .8, .8, 2.2),
)


@dataclass(frozen=True)
class Case:
    kind: str = "baseline"
    voltage: float = 20
    hz: int = 50
    load_a: float = .5  # Total 5 V output load, not ESP32 current alone.
    corner: Corner = CORNERS[1]
    cap_uf: float = 100  # Nominal C1; apply corner tolerance separately.
    phase: float = 0  # Fraction of a RECTIFIED period (180 degrees of AC).
    duration_ms: float = 0
    remaining: float = 1  # Supply amplitude fraction during the disturbance.
    step_us: float = 10

    @property
    def cut_time(self):
        return .2 + (self.phase / (2 * self.hz) if self.hz else 0)

    @property
    def stop_time(self):
        return self.cut_time + self.duration_ms / 1000 + .04


def deck(case, trace=False):
    """Bridge equivalent: abs(source) minus two diode drops, with reverse blocking."""
    c = case.corner
    if case.hz:
        source = f"SIN(0 {math.sqrt(2) * case.voltage:.12g} {case.hz})"
    else:
        source = str(case.voltage)
    # Precharge selects the operating branch; this study deliberately excludes startup.
    initial = case.voltage * (math.sqrt(2) if case.hz else 1) - 2 * c.diode_v
    cut = case.cut_time
    restore = cut + case.duration_ms / 1000
    envelope = (f"PWL(0 1 {cut:.12g} 1 {cut + 1e-6:.12g} {case.remaining} "
                f"{restore:.12g} {case.remaining} {restore + 1e-6:.12g} 1)"
                if case.duration_ms else "1")
    crossing = (f".meas tran crossing WHEN v(vin_rect)={UVLO_FALL:.12g} FALL=1 TD={cut:.12g}\n"
                if case.duration_ms else "")
    control = (".control\nset wr_singlescale\nset wr_vecnames\nrun\n"
               "wrdata trace.tsv v(vin_rect) v(bulk)\nquit\n.endc\n" if trace else "")
    return f"""FieldNode input hold-up: {case.kind}
* Equivalent full-wave bridge; fixed diode-drop sensitivity, not a vendor IC model.
* Below 1 V the constant-power sink becomes resistive solely for numerical continuation.
* DO NOT interpret load behavior or rail recovery after the first UVLO crossing.
.param pin={5 * case.load_a / c.efficiency:.12g}
VLINE line 0 {source}
VENV envelope 0 {envelope}
BRECT bridge_source 0 V=max(abs(V(line))*V(envelope)-{2 * c.diode_v:.12g},0)
RSOURCE bridge_source rect {c.source_ohm}
SBRIDGE rect vin_rect rect vin_rect IDEAL_RECTIFIER
.model IDEAL_RECTIFIER SW(Ron=1u Roff=1G Vt=0 Vh=0)
R_ESR vin_rect bulk_top {c.esr_ohm}
VMON bulk_top bulk 0
C1 bulk 0 {case.cap_uf * c.cap_factor:.12g}u IC={initial:.12g}
C23 vin_rect 0 {c.ceramic_uf}u IC={initial:.12g}
R13 vin_rect en 1Meg
R14 en 0 187k
BLOAD vin_rect 0 I={{pin*V(vin_rect)/max(V(vin_rect)*V(vin_rect),1)}}
.options reltol=1e-5 abstol=1e-10
* The 150-200 ms baseline spans whole rectified cycles at both 50 and 60 Hz.
.tran {case.step_us}u {case.stop_time:.12g} 150m {case.step_us}u uic
.meas tran before_min MIN v(vin_rect) FROM=150m TO=200m
.meas tran before_max MAX v(vin_rect) FROM=150m TO=200m
.meas tran at_cut FIND v(vin_rect) AT={cut:.12g}
.meas tran after_min MIN v(vin_rect) FROM={cut:.12g} TO={case.stop_time:.12g}
.meas tran cap_rms RMS i(VMON) FROM=150m TO=200m
{crossing}{control}.end
"""


def parse_measurements(text):
    # ngspice can return success even after an aborted analysis. Never trust exit code alone.
    fatal = ("timestep too small", "run simulation(s) aborted", "fatal error", "singular matrix")
    if any(message in text.lower() for message in fatal):
        raise RuntimeError("ngspice convergence/analysis failure")
    values = {name: float(value) for name, value in re.findall(
        r"^([a-z_]+)\s*=\s*([-+0-9.eE]+)", text, re.MULTILINE)}
    required = {"before_min", "before_max", "at_cut", "after_min", "cap_rms"}
    if not required <= values.keys() or not all(math.isfinite(x) for x in values.values()):
        raise RuntimeError(f"Missing or nonfinite ngspice measurements: {values}")
    # A missing crossing is expected only when voltage stays above the threshold.
    if "crossing" not in values and values["after_min"] < UVLO_FALL - 1e-4:
        # Baseline cases have no crossing measurement; the caller classifies them separately.
        values["no_crossing_below_threshold"] = True
    return values


def simulate(case, directory, executable="ngspice", trace=False):
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "input.cir"
    path.write_text(deck(case, trace))
    completed = subprocess.run([executable, "-n", "-b", path.name], cwd=directory,
                               capture_output=True, text=True, timeout=30)
    output = completed.stdout + completed.stderr
    (directory / "ngspice.log").write_text(output)
    if completed.returncode:
        raise RuntimeError(f"ngspice exited {completed.returncode}: {directory}")
    try:
        values = parse_measurements(output)
    except RuntimeError as error:
        raise RuntimeError(f"{error}; see {directory / 'ngspice.log'}") from error
    baseline_ok = values["before_min"] > UVLO_FALL
    if case.duration_ms and baseline_ok and values.get("no_crossing_below_threshold"):
        raise RuntimeError(f"Unmeasured UVLO crossing: {directory}")
    first_crossing = values.get("crossing")
    hold_ms = ((first_crossing - case.cut_time) * 1000
               if first_crossing is not None and baseline_ok else None)
    return dict(**asdict(case), **{k: v for k, v in values.items()
                                  if k != "no_crossing_below_threshold"},
                baseline_ok=baseline_ok,
                survived=baseline_ok and values["after_min"] > UVLO_FALL,
                hold_ms=hold_ms, circuit=str(path.resolve()))


def cases(phases):
    result = [Case(voltage=v, hz=f, load_a=load, corner=c)
              for (v, f), load, c in itertools.product(INPUTS, (.05, .2, .43, .5), CORNERS)]
    # End-user disturbances at the minimum qualified inputs and high sustained loads.
    for hz, load in itertools.product((0, 50, 60), (.43, .5)):
        for phase in ([i / phases for i in range(phases)] if hz else [0]):
            base = Case(hz=hz, load_a=load, phase=phase)
            for duration in (1, 2, 5, 10, 20):
                result.append(replace(base, kind="outage", duration_ms=duration, remaining=0))
            for remaining in (.8, .5):
                result.append(replace(base, kind="sag", duration_ms=20, remaining=remaining))
            result.append(replace(base, kind="hold", duration_ms=100, remaining=0))
    # Compare larger nominal capacitors under identical ESR/source/load assumptions.
    for capacitance, hz in itertools.product((220, 470), (0, 50, 60)):
        for phase in ([i / phases for i in range(phases)] if hz else [0]):
            base = Case(hz=hz, cap_uf=capacitance, phase=phase)
            for duration in (10, 20, 100):
                result.append(replace(base, kind="hold" if duration == 100 else "outage",
                                      duration_ms=duration, remaining=0))
    return result


def span(rows, key, digits=2):
    values = [r[key] for r in rows if r[key] is not None]
    if not values:
        return "not reached"
    low, high = f"{min(values):.{digits}f}", f"{max(values):.{digits}f}"
    return low if low == high else f"{low}-{high}"


def report(rows, phases):
    lines = ["# Input dips and hold-up (ngspice)", "",
             f"Conservative falling UVLO: **{UVLO_FALL:.3f} V**; rising threshold: {UVLO_RISE:.3f} V.",
             "Thresholds include datasheet EN limits, R13 1%, and R14 0.1% tolerances.",
             "Loads below are TOTAL 5 V rail currents, not ESP32 current alone.", "",
             "## Normal operation", "",
             "All nine qualified AC/DC inputs, 50/200/430/500 mA loads, and three source/capacitor corners.",
             "10 ohm source impedance is an additional stress case, not a board specification.", "",
             "| Corner | Minimum rectified input V | Margin above falling UVLO V | Cases below UVLO |",
             "| --- | ---: | ---: | ---: |"]
    for c in CORNERS:
        group = [r for r in rows if r["kind"] == "baseline" and r["corner"]["name"] == c.name]
        minimum = min(r["before_min"] for r in group)
        lines.append(f"| {c.name} | {minimum:.2f} | {minimum - UVLO_FALL:.2f} | "
                     f"{sum(not r['baseline_ok'] for r in group)}/{len(group)} |")
    lines += ["", "## Complete loss of input: time to first UVLO crossing", "",
              "Conservative corner, 20 V input, C1 at -20% tolerance. No cooling/thermal assumptions.",
              f"AC interruption onset swept at {phases} phases per rectified period; DC has one onset.",
              "Sampled extrema are not mathematical worst-case guarantees. More phases can refine them.", "",
              "| Nominal C1 uF | 5 V load mA | 20 VDC ms | 20 VAC/50 Hz ms | 20 VAC/60 Hz ms |",
              "| ---: | ---: | ---: | ---: | ---: |"]
    for capacitance, load in ((100, .43), (100, .5), (220, .5), (470, .5)):
        groups = [[r for r in rows if r["kind"] == "hold" and r["cap_uf"] == capacitance
                   and r["load_a"] == load and r["hz"] == hz] for hz in (0, 50, 60)]
        lines.append(f"| {capacitance} | {load * 1000:g} | "
                     + " | ".join(span(g, "hold_ms") for g in groups) + " |")
    lines += ["", "## Short outages: all sampled phases above falling UVLO?", "",
              "Includes the outage AND 40 ms after source restoration. No phase-success percentages.",
              "A larger capacitor is a what-if, not an approved BOM substitution.", "",
              "| Nominal C1 uF | Load mA | Supply | 1 ms | 2 ms | 5 ms | 10 ms | 20 ms |",
              "| ---: | ---: | --- | --- | --- | --- | --- | --- |"]
    for capacitance, load, hz in itertools.product((100, 220, 470), (.43, .5), (0, 50, 60)):
        group = [r for r in rows if r["kind"] == "outage" and r["cap_uf"] == capacitance
                 and r["load_a"] == load and r["hz"] == hz]
        if not group:
            continue
        statuses = []
        for duration in (1, 2, 5, 10, 20):
            points = [r for r in group if r["duration_ms"] == duration]
            statuses.append("not tested" if not points else
                            ("above UVLO" if all(r["survived"] for r in points) else "crosses UVLO"))
        supply = f"20 VAC/{hz} Hz" if hz else "20 VDC"
        lines.append(f"| {capacitance} | {load * 1000:g} | {supply} | " + " | ".join(statuses) + " |")
    lines += ["", "## 20 ms voltage sags (outside qualified supply range)", "",
              "100 uF C1, 500 mA total 5 V load, conservative corner.", "",
              "| Remaining source amplitude | 20 VDC | 20 VAC/50 Hz | 20 VAC/60 Hz |",
              "| --- | --- | --- | --- |"]
    for remaining in (.8, .5):
        statuses = []
        for hz in (0, 50, 60):
            group = [r for r in rows if r["kind"] == "sag" and r["remaining"] == remaining
                     and r["load_a"] == .5 and r["hz"] == hz]
            statuses.append("above UVLO" if all(r["survived"] for r in group) else "crosses UVLO")
        lines.append(f"| {remaining * 100:g}% | " + " | ".join(statuses) + " |")
    lines += ["", "## Scope", "",
              f"- {len(rows)} ngspice cases. Every deck and log retained in cases/.",
              "- The bridge uses two fixed forward drops and ideal reverse blocking, not a vendor diode model.",
              "- C1 capacitance/ESR, derated C2/C3, source resistance, and constant-power demand are included.",
              "- No LM5164 switching/control model. Analysis is meaningful only until first UVLO crossing.",
              "- After crossing, the load is an artificial numerical continuation, NOT actual buck behavior.",
              "- Above UVLO does not prove the 5 V/3.3 V rails stay in tolerance or that the ESP32 never resets.",
              "- No transformer inductance/regulation, inrush qualification, surge/EMI, or cold ESR validation.",
              "- Increasing C1 also changes charging current, fuse stress, cost and fit. Check those separately.",
              "- See simulations/input_hold_up.md for assumptions, validation and how to reproduce.", ""]
    return "\n".join(lines)


def comparison_plot(rows, output, executable):
    """Export inspectable traces and an SVG, stopping each curve at UVLO."""
    traces = []
    for cap in (100, 220, 470):
        selected = min((r for r in rows if r["kind"] == "hold" and r["hz"] == 50
                        and r["load_a"] == .5 and r["cap_uf"] == cap), key=lambda r: r["hold_ms"])
        case = Case(kind="hold", cap_uf=cap, phase=selected["phase"], duration_ms=100, remaining=0)
        directory = output / f"trace-{cap}uF"
        measured = simulate(case, directory, executable, trace=True)
        points = []
        for line in (directory / "trace.tsv").read_text().splitlines()[1:]:
            time, voltage, _bulk = map(float, line.split())
            ms = (time - case.cut_time) * 1000
            if 0 <= ms <= measured["hold_ms"]:
                points.append((ms, voltage))
        points.append((measured["hold_ms"], UVLO_FALL))
        traces.append((cap, points))
    width, height = 880, 500
    left, top, plot_w, plot_h = 75, 100, 755, 305
    xmax = math.ceil(max(points[-1][0] for _, points in traces) / 5) * 5
    def x(t):
        return left + plot_w * t / xmax
    def y(v):
        return top + plot_h * (30 - v) / 25
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
           '<rect width="100%" height="100%" fill="#fff"/>',
           '<g font-family="sans-serif" fill="#222">',
           '<text x="75" y="32" font-size="20">Input hold-up after complete source loss</text>',
           '<text x="75" y="57" font-size="13">20 VAC / 50 Hz, 500 mA at 5 V, conservative corner; weakest sampled phase for each C1</text>']
    for voltage in (5, 10, 15, 20, 25, 30):
        svg += [f'<path d="M{left} {y(voltage):.1f} H{left + plot_w}" stroke="#e5e7eb"/>',
                f'<text x="62" y="{y(voltage) + 4:.1f}" text-anchor="end" font-size="12">{voltage} V</text>']
    for i in range(6):
        t = xmax * i / 5
        svg += [f'<path d="M{x(t):.1f} {top} V{top + plot_h}" stroke="#e5e7eb"/>',
                f'<text x="{x(t):.1f}" y="427" text-anchor="middle" font-size="12">{t:g}</text>']
    svg += [f'<path d="M{left} {y(UVLO_FALL):.1f} H{left + plot_w}" stroke="#b91c1c" stroke-dasharray="6 4"/>',
            f'<text x="{left + plot_w}" y="{y(UVLO_FALL) + 17:.1f}" text-anchor="end" fill="#b91c1c" font-size="12">Falling UVLO: {UVLO_FALL:.2f} V</text>']
    for index, ((cap, points), color) in enumerate(zip(traces, ("#2563eb", "#15803d", "#7c3aed"))):
        coordinates = " ".join(f"{x(t):.2f},{y(v):.2f}" for t, v in points)
        svg += [f'<polyline points="{coordinates}" fill="none" stroke="{color}" stroke-width="2"/>',
                f'<text x="{75 + index * 250}" y="83" font-size="13" fill="{color}">{cap} uF nominal: {points[-1][0]:.2f} ms</text>']
    svg += ['<text x="450" y="453" text-anchor="middle" font-size="13">Time since input loss (ms)</text>',
            '<text x="75" y="482" font-size="12">Curves stop at UVLO. This is input-energy reserve, not a prediction of ESP32 reset timing.</text>',
            '</g></svg>']
    (output / "hold-up.svg").write_text("\n".join(svg) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ngspice", default="ngspice")
    parser.add_argument("--phases", type=int, default=64, help="AC phases per rectified period (4 to 128)")
    parser.add_argument("--jobs", type=int, default=4, help="Parallel ngspice processes (1 to 8)")
    parser.add_argument("--output", type=Path, default=ROOT / "out/input-hold-up")
    args = parser.parse_args()
    if not 4 <= args.phases <= 128 or not 1 <= args.jobs <= 8:
        parser.error("Use 4..128 phases and 1..8 jobs")
    executable = shutil.which(args.ngspice)
    if executable is None:
        parser.error("ngspice not found; install it or supply --ngspice /path/to/ngspice")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    planned = cases(args.phases)
    print(f"Running {len(planned)} ngspice cases using {args.jobs} processes...", flush=True)
    def run(item):
        index, case = item
        row = simulate(case, output / "cases" / f"{index:04d}", executable)
        row["circuit"] = str(Path(row["circuit"]).relative_to(output))
        return row
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        rows = list(pool.map(run, enumerate(planned)))
    version = subprocess.run([executable, "--version"], capture_output=True, text=True, check=True).stdout
    (output / "results.json").write_text(json.dumps(dict(
        ngspice_version=version, phases=args.phases, uvlo_falling_v=UVLO_FALL,
        uvlo_rising_v=UVLO_RISE, cases=rows), indent=2) + "\n")
    flat = [dict(r, corner=r["corner"]["name"]) for r in rows]
    fields = sorted(set().union(*(row.keys() for row in flat)))
    with (output / "cases.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(flat)
    text = report(rows, args.phases)
    (output / "report.md").write_text(text)
    comparison_plot(rows, output, executable)
    print(text)
    print(f"Report, circuits and waveforms: {output}")


if __name__ == "__main__":
    main()
