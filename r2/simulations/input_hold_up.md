# Input dips and capacitor hold-up

## What this tells us

The fitted **100 µF C1 has useful margin against ordinary AC ripple**, but only
millisecond-scale reserve when the supply disappears at high load. This study
screens input energy, not whether the ESP32 resets or the output rails regulate.
It makes no changes to the production schematic, PCB, or BOM.

The existing 500 mA stress envelope includes both R2 relays: the thermal model's
345 mA ESP32 case plus 25 mA external load, miscellaneous loads, and two
30 mA coils with 3 mA indicators totals approximately 444 mA on the 5 V rail.
The 430 mA sensitivity point is not the R2 both-on maximum. No hold-up model
load increase is needed; verify actual peak current and supply impedance in hardware.

With **500 mA total load on the 5 V rail**, the conservative assumptions below,
and 64 interruption phases per rectified AC cycle:

| Nominal C1 | 20 VDC hold-up | 20 VAC / 50 Hz hold-up | 20 VAC / 60 Hz hold-up |
| ---: | ---: | ---: | ---: |
| 100 µF (fitted) | 2.70 ms | 1.08-7.36 ms | 1.86-7.32 ms |
| 220 µF (what-if) | 5.84 ms | 8.30-15.34 ms | 9.19-15.12 ms |
| 470 µF (what-if) | 12.38 ms | 23.39-30.64 ms | 24.16-30.23 ms |

Times end at the **first crossing of 9.225 V**, the conservative falling
undervoltage-lockout (UVLO) threshold. AC ranges reflect the sampled interruption
phases, not uncertainty bounds or a probability distribution. A loss just before
reservoir recharge is much worse than a loss near the voltage peak.

Other findings:

- All 108 normal-input cases stay above UVLO: the lowest rectified input is
  **17.67 V** in the nominal corner, **13.10 V** in the conservative corner, and
  **11.42 V** in the 10 ohm weak-source stress corner. The conservative minimum
  has **3.87 V margin** above the threshold.
- At 500 mA with fitted C1, 1 ms outages stay above UVLO at all sampled phases;
  2 ms outages cross it at some phases on both 50 and 60 Hz AC. On 20 VDC, 2 ms
  stays above it. A 5 ms outage crosses it for every supply type at some onset.
- At 430 mA with fitted C1, 2 ms outages stay above UVLO across the sampled
  phases, but 5 ms outages do not. This is a sensitivity point, not a measured
  board load or a guaranteed maximum load for the ESP32.
- A 20 ms sag from 20 VAC to 16 VAC crosses UVLO at some phases at 500 mA.
  The equivalent 20 VDC to 16 VDC sag stays above it. Sags to 50% amplitude
  cross it for all three supply types at some onset. These sags are outside
  the specified continuous supply envelope.
- 220 µF does not cover 10 ms outages at every sampled phase. 470 µF covers
  20 ms on 20 VAC and 10 ms on 20 VDC under these assumptions, but not 20 ms
  on 20 VDC.

**Recommendation:** keep 100 µF if brief supply losses and occasional restarts
are acceptable. This model does not justify increasing it just for ordinary
AC ripple. If bridging a full 20 ms AC interruption matters, 470 µF is a useful
candidate to evaluate, not a drop-in recommendation. Check its voltage rating,
capacitance at temperature, ESR, ripple rating, footprint/enclosure fit, bridge
charging pulses, and fuse/inrush stress before selecting a part. A regulated DC
source with its own hold-up is another option. The model does not include any
energy stored inside an upstream supply.

## Run

Requires **ngspice** on PATH, plus standard-library Python. Python generates
circuits, launches ngspice, parses measurements, and writes reports/plots;
**ngspice performs the transient integration**. No Python SPICE library,
hand-written transient solver, or LM5164 switching model is used here.

```sh
just input-hold-up
just input-hold-up-test
# Equivalent standalone command:
python3 simulations/input_hold_up.py
# Denser phase sweep, kept separately:
python3 simulations/input_hold_up.py --phases 128 --output out/input-hold-up-128
```

`--ngspice /path/to/ngspice`, `--jobs 1..8`, and `--output` are supported.
The default uses four parallel processes and 64 phases, totaling **2,946 cases**
plus three waveform reruns. It invokes `ngspice -n -b` to ignore local/user
spiceinit settings. Version information is retained in the output.

Generated, gitignored files under `out/input-hold-up/`:

- `report.md`: normal ripple, hold-up, outages, and sag summaries.
- `results.json`: every case's full assumptions and measurements.
- `cases.csv`: flat measurements with named corners. Circuit paths in both
  data files are relative to the output directory.
- `cases/NNNN/input.cir` and `ngspice.log`: reproducible circuits and raw logs.
- `hold-up.svg`: comparison at each capacitor's weakest sampled 50 Hz phase.
- `trace-100uF/`, `trace-220uF/`, `trace-470uF/`: circuit, log, and `trace.tsv`
  containing time in seconds, rectified input voltage, and C1 internal voltage.
  The SVG stops at UVLO; the raw traces continue numerically beyond it.

Without ngspice, the numerical/CLI tests are explicitly skipped; passing the
remaining unit tests alone does not validate transient integration.

## Circuit and assumptions

```text
AC sine or DC source -> full-wave bridge equivalent -> source resistance
                    -> VIN_RECT -> C1 with series ESR, parallel C2/C3
                                -> constant-power load + R13/R14 divider

Vbridge = max(abs(Vsource) * disturbance_amplitude - 2 * diode_drop, 0)
Pinput = 5 V * total_5V_load / efficiency
Iload = Pinput / VIN_RECT                 (above 1 V)
```

An ideal reverse-blocking switch prevents the reservoir discharging back into
the source. Two fixed diode drops approximate the bridge, not its full I-V
curve. Series source resistance represents combined transformer, wiring, and
fuse-path uncertainty; transformer inductance and regulation are not modeled.

| Parameter | Nominal | Conservative | Weak-source stress |
| --- | ---: | ---: | ---: |
| Buck-stage efficiency | 86.8% | 80% | 80% |
| Forward drop per diode | 0.8 V | 1.1 V | 1.1 V |
| Combined source resistance | 1 ohm | 3 ohm | 10 ohm |
| C1 fraction of nominal | 100% | 80% | 80% |
| C1 effective ESR | 0.44 ohm | 0.80 ohm | 0.80 ohm |
| Combined C2/C3 capacitance | 4.4 µF | 2.2 µF | 2.2 µF |

C1's -20% capacitance tolerance is specified at 20°C, 120 Hz. ESR values are
**assumed effective low-frequency values**, not guaranteed datasheet limits.
The fitted part's 0.11 ohm maximum impedance is at 100 kHz and must not be
substituted as its 100/120 Hz ESR. Ceramic derating to 50% is also an assumption,
not a measured bias curve. These three bundled corners are sensitivity cases,
not an exhaustive independent tolerance sweep, cold-temperature qualification,
or lifetime-aging model.

Efficiency is an assumed bracket around the prior nominal WEBENCH estimate,
not a characterized efficiency map. It includes converter loss; quiescent loss
is not added a second time. The diode's 1.1 V value is the datasheet maximum at
1 A and 25°C, not a bound across all pulse currents and temperatures. Larger
capacitors retain 0.80 ohm ESR so they receive no assumed ESR improvement from
an unselected part.

Normal cases cover 20/24/30 VAC at both 50/60 Hz and 20/24/40 VDC, crossed with
50/200/430/500 mA total 5 V loads and all three corners. The load includes
whatever the board draws from 5 V: the 3.3 V LDO, relay, indicators, and any
external load. It is **not ESP32 current alone**. It is constant through the
simulation; no firmware-specific Wi-Fi burst profile is assumed.

Disturbances use the conservative corner at the minimum specified 20 V input:

- Fitted C1, 430/500 mA: complete losses for 1/2/5/10/20 ms, 20 ms sags to
  80%/50% of source amplitude, and 100 ms loss for time-to-UVLO measurement.
- 220/470 µF C1, 500 mA: 10/20 ms outages and 100 ms loss.
- AC onset phases span one rectified period, starting at 200 ms; DC has one
  onset. The amplitude envelope has 1 µs edges.

Capacitors are precharged to the unloaded source peak minus bridge drops to
select the running constant-power operating branch. The first 150 ms is
excluded, and baseline measurements span 150-200 ms: five rectified cycles at
50 Hz and six at 60 Hz. **Startup and inrush are deliberately not simulated.**

## UVLO and interpretation boundary

For R13 = 1 MΩ ±1% and R14 = 187 kΩ ±0.1%:

```text
VIN_threshold = VEN_threshold * (1 + R13/R14)
Worst falling = 1.44 * (1 + 1e6*1.01 / (187e3*0.999)) = 9.225325 V
Worst rising  = 1.55 * (1 + 1e6*1.01 / (187e3*0.999)) = 9.930038 V
```

Nominal falling/rising thresholds are 8.887/9.521 V. Falling, not rising, is the
appropriate threshold when an already-running supply loses input energy.
The circuit includes the nominal divider's leakage load; the comparison
threshold includes its tolerances and the datasheet EN threshold limits.
EN pin leakage and resistor temperature drift are not separately modeled.
The rising threshold is informational, not a simulated restart condition.

An outage/sag is marked above UVLO only if the baseline **and the entire
outage plus 40 ms after restoration** remain above the falling threshold.
Restoration near an AC zero crossing can delay capacitor recharge. A crossing
at any sampled phase means the all-phase result is "crosses UVLO"; it does
not mean every phase crosses, nor is a sampling percentage a real failure rate.

At the first crossing the physical interpretation stops. The artificial load
continues below UVLO and becomes resistive below 1 V to permit numerical
continuation. Raw post-crossing minima/recovery traces do **not** predict a real
buck's behavior. There is no LM5164 switching/control, current-limit, soft-start,
output capacitor, 5 V/3.3 V regulation, brownout/reset, or firmware recovery
model. Staying above input UVLO is necessary but not sufficient for uninterrupted
operation. Surge/EMI, fuse clearing, temperature feedback, and mechanical
capacitor substitution approval are also outside scope.

## Validation

Validated with ngspice 47. Tests cover:

- Divider thresholds, phase timing, load/capacitance values, and sweep coverage.
- Missing measurements, failed analyses, and unmeasured threshold crossings.
  ngspice exit status alone is not accepted as proof of a completed simulation.
- Independent reservoir reference in `simulations/thermal.md:222`: 20 VAC,
  50 Hz, 3 ohm source, 2.6 W, 80 µF, negligible ESR/ceramics gives about
  15.0768 V minimum and 0.201731 A C1 RMS current. That reference also agrees
  with the separate thermal model's Python reservoir integrator.
- Analytical constant-power capacitor discharge, including divider leakage:
  `t = C*R/2 * ln((P + Vstart²/R)/(P + Vthreshold²/R))`, where R = 1.187 MΩ.
- Larger-capacitor monotonicity, short/long DC outages, and agreement of the
  trace/control and batch-measurement paths.
- 10 µs versus 5 µs maximum timestep, with 0.01 ms hold-up and 0.02 V baseline
  agreement tolerances.
- End-to-end CLI generation, JSON/CSV agreement, resolvable circuit paths,
  waveform exports, and well-formed SVG output.

The default phase resolution is a sampling choice, not a worst-case guarantee.
The 16-to-64-phase check exposed a previously missed 2 ms / 60 Hz crossing at
500 mA, so coarse sampling should not be used to claim interruption immunity.
A further **1,536-case, 128-phase check** of AC hold-up and the 2 ms outages
changed the sampled minimum hold-up by at most **0.026 ms**, with no change to
the 64-phase 2 ms outage classifications. Its smallest 500 mA hold-up values
were 1.076 ms (100 µF, 50 Hz), 1.856 ms (100 µF, 60 Hz), 8.273 ms (220 µF,
50 Hz), and 23.370 ms (470 µF, 50 Hz). Numerical phase/timestep uncertainty is
small compared with the unmeasured physical assumptions.

Tests establish numerical consistency, not the physical accuracy of the source,
efficiency, and capacitor assumptions. Bench measurement of VIN_RECT with the
actual supply and firmware is the useful next validation step.

## Sources

- `SOW.md:83`: specified continuous AC/DC supply envelope.
- `circuit.py:44`: input components and divider values.
- `datasheets/U1_LM5164.md:180`: rising/falling EN limits.
- `datasheets/C1_100ZLJ100M12.5X16.md:17`: fitted capacitor specifications.
- `datasheets/BR1_ABS10A-13.md:87`: bridge forward-drop condition.
- `simulations/thermal.md:102`: electrical sensitivity assumptions.
