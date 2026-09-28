# AG110X80X45T enclosure thermal screening

## Run

```sh
just thermal
just thermal-test
# Alternative average load and environment:
uv run python simulations/thermal.py --ambient 25 --esp-ma 50 100 --external-ma 0
```

Standard-library Python only. `out/thermal/report.md`, `results.json`, and
`cases.csv` contain the summary, assumptions, and all individual cases. The
output directory is gitignored. `--output` selects a different destination.

This is an **uncalibrated steady-state heat-flow model**, not a 3D thermal FEM,
CFD calculation, hardware qualification, or a prediction of service life.
It does not reuse the simplified LM5164 switching model. No production circuit,
PCB, or enclosure modifications are made.

## User-provided enclosure

- DEEVECI AG110X80X45T: assume the model code denotes external dimensions
  **110 x 80 x 45 mm**. This has not been checked against a mechanical drawing.
- ABS housing, sealed against bulk airflow. Wall thickness, grade, color,
  lid transparency, mounting and sunlight exposure are not confirmed.
- White nylon M8x1.25-10 pressure-equalization breather. No pressure/flow curve,
  membrane area or installation drawing was provided. Give it **zero cooling
  credit**: occasional pressure equalization is not continuous cooling airflow.
  Its white color does not establish the enclosure's solar absorption.
- The seller's AI overview and IP claims do not establish thermal properties
  or certify the assembled enclosure. No waterproof rating is inferred here.

## Circuit and load cases

Use the 85 x 40 mm, 1.6 mm four-layer PCB specification from `SOW.md:33`.
The two PCB faces provide 0.0068 m² of nominal exchange area. Copper planes,
thermal vias, package-to-board contacts, component bodies and their exact
locations are **not spatially resolved**. A common board node approximates
heat spreading; local thermal-resistance and hotspot allowances account for
some, but not all, uncertainty. No heat map is produced.

Run all nine input conditions: 20/24/30 VAC at 50/60 Hz and 20/24/40 VDC.
Run 0, 1, and 2 energized relays and these **assumed sustained average** ESP32
currents: 50, 100, 200 and 345 mA. Either independently switched relay has the same
load, so their single-on states share one thermal case. Both-on is the conservative
continuous-duty case. The first three currents are sensitivity points, not measured
firmware consumption. The 345 mA point is the datasheet's highest listed Wi-Fi
TX current applied continuously, not a claim that normal firmware draws this
average. It is not a guaranteed maximum over all chip/process/temperature cases.

Additional loads:

- 25 mA externally exported 3.3 V load by default, controllable with
  `--external-ma`. Its regulator losses heat the board; the exported 3.3 V
  power heats something **outside** this enclosure. Change this accounting if
  the accessory is inside the box.
- 5 mA miscellaneous 3.3 V allowance for indicators, pull-ups, etc.
- 3 mA power indicator and an extra 3 mA indicator per energized relay.
- 30 mA / 150 mW per energized relay coil, up to 60 mA / 300 mW for both.
  Including both indicators, the two channels draw 66 mA / 330 mW.
  This uses the room-temperature
  nominal value; hot-coil resistance normally reduces dissipation at fixed 5 V.
- 33 µA LDO ground current; 20 mW input-side miscellaneous loss allowance.
- Relay-contact heating is excluded: this is the documented opener
  push-button application, not a continuously loaded 1 A relay power circuit.
  For the latter, add contact/terminal losses and reassess.

## Power calculation

```text
I_LDO = I_ESP32 + I_misc_3V3 + I_external
P_U3 = (5 - 3.3) * I_LDO + 5 * I_ground
P_ESP32 = 3.3 * I_ESP32
P_buck_loss = P_5V_output * (1 / efficiency - 1)
P_bridge = 2 * diode_drop * mean_rectifier_current
P_C1 = I_LF_rms² * ESR_LF + I_HF_rms² * 0.11 ohm
```

All ESP32 electrical power is treated as internal heat, conservatively ignoring
escaping RF energy. Conversion loss includes the LM5164, inductor, C9 and other
buck-stage passives. Those losses are **not added again** as separate heat.
The U1 junction estimate assigns all converter loss to U1, conservatively,
rather than claiming an accurate split of switching and magnetic losses.

A separate bridge/reservoir calculation supplies a constant average-power load:

```text
C * dV/dt = max((sqrt(2) * VAC * abs(sin(w*t)) - 2*VF - V) / Rsource, 0) - P/V
```

Backward Euler is solved analytically each time step. Simulate 30 rectified
cycles, discard 20, and measure the last 10. There are 1000 steps per rectified
cycle. DC uses the exact positive solution of `V = Vsource - 2*VF - Rsource*P/V`.
A collapsed bus or AC undervoltage rejects the constant-power approximation.
This is not an inrush simulation. The assumed source resistance is outside the
box, so its heat is excluded. Capacitor ESR heat does not feed back into the
reservoir voltage; it is a small first-order correction in these cases.

For high-frequency ripple, use the ideal CCM buck relationships with 47 µH and
303 kHz. Assign all input HF ripple to C1 despite C2/C3, and all triangular output
ripple to C9 despite C7/C8. C9 uses 0.15 ohm for self-heating. These are screening
approximations, especially at light-load pulse skipping. Unspecified firmware
burst shapes can change RMS losses at the same average current.

### Electrical sensitivity endpoints

| Parameter | Lower-loss endpoint | Higher-loss endpoint | Status |
| --- | ---: | ---: | --- |
| Buck-stage efficiency | 90% | 80% | Assumed bracket around prior nominal WEBENCH estimate (~86.8%), not validated at every input/load |
| Forward drop per bridge diode | 0.7 V | 1.1 V | Approximation; 1.1 V is datasheet max at 1 A, 25°C, not a universal temperature/pulse bound |
| External source resistance | 0.5 ohm | 3 ohm | Assumed transformer/wiring range |
| C1 capacitance | 120 µF | 80 µF | Nominal 100 µF ±20% |
| C1 low-frequency effective ESR | 0.22 ohm | 0.80 ohm | Assumed; do not use 100 kHz impedance as 100/120 Hz ESR |

C1's 0.11 ohm maximum 100 kHz impedance and 0.50 multiplier for 120 Hz ripple
current suggest appreciably more low-frequency heating. The assumed ESR range
is **not** a datasheet-guaranteed bound. C2/C3 reservoir contribution is omitted
in this thermal current estimate. The two endpoint sets are crossed with all
inputs and cooling/solar scenarios; this is not a full independent tolerance
sweep or a probability model.

## Heat-flow model

Steady state is appropriate for hours/days of operation. No unverified heat
capacities are used to fabricate a warm-up time.

```text
component heat -> common PCB -> convection -> cavity air -> inner wall
                            -> radiation ---------------> inner wall
inner wall -> ABS conduction -> outer wall -> convection + radiation -> ambient
```

Convection follows `Q = h * A * delta_T`; gray-body radiation uses the
Stefan-Boltzmann law with absolute temperatures. Air temperature is solved from
zero net heat accumulation between PCB and inner shell. Wall conduction uses
`R = thickness / (k_ABS * inner_area)`. External surroundings are assumed to be
at outside air temperature; a hot mounting wall, cold night sky, wind or rain
needs separate boundary conditions. No mounting-screw/wire heat extraction is
credited. A blocked rear face removes that face from exterior heat exchange.

### Thermal sensitivity endpoints

| Parameter | Better cooling | Poorer cooling |
| --- | ---: | ---: |
| ABS wall thickness | 2 mm | 3 mm |
| ABS conductivity, assumed | 0.25 W/(m K) | 0.18 W/(m K) |
| Internal natural-convection coefficient | 5 W/(m² K) | 2 W/(m² K) |
| External natural-convection coefficient | 8 W/(m² K) | 3 W/(m² K) |
| Long-wave emissivity (PCB and shell) | 0.95 | 0.85 |
| Effective PCB exchange area | 100% of both faces | 65% of both faces |
| Rear face | Exposed | Blocked |
| U1 effective junction-to-common-board path | 16 K/W | 45 K/W |
| U3 effective junction-to-common-board path | 35 K/W | 70 K/W |
| C1 self-heating resistance | 40 K/W | 100 K/W |
| C9 self-heating resistance | 60 K/W | 150 K/W |
| Unresolved capacitor-neighborhood hotspot | 0 K/W of internal electrical heat | 5 K/W of internal electrical heat |

These are explicitly **assumed sensitivity values**, not extracted PCB or
measured material properties. IC path choices are informed by package thermal
metrics: LM5164 RθJB = 16.1 K/W; fitted TLV75733 **DYD exposed-pad** package
RθJC(bottom) = 34.3 and RθJB = 45.8 K/W. These metrics have different test
boundaries and cannot be added together or treated as exact in-system paths.
The TLV757 SOT-23 DBV symbol name is not its fitted thermal package.

Junction estimates use `T_PCB + P_device * R_local`. Datasheet RθJA is **not**
added on top of a heated board: that would count part of the board-to-air path
twice. Capacitor screening temperatures use the PCB proxy plus the assumed
local hotspot and `P_cap * R_self`; they are not core-temperature predictions.

### Sunlight

Because actual exposure, color and lid transparency are unknown, run:

1. **Shade:** no solar input.
2. **Sun, opaque:** 1000 W/m² on maximum projected box area, effective absorption
   0.3 or 0.9; all absorbed heat goes into the outer shell.
3. **Sun, internal absorption:** same incident flux and absorption, but half
   of total absorbed heat is deposited at the common PCB node. This intentionally
   adverse case explores a light-transmitting lid or internally absorbed solar
   energy. It is not a measured transmission coefficient or an assertion that
   the user's lid is transparent.

The maximum projected area is about 0.0107 m². Absorbed sunlight in these cases
is approximately **3.2-9.6 W**, potentially much larger than circuit heat.
Solar energy deposited inside is counted only once in overall energy balance.
The extreme internal-absorption cases exceed component/material operating
ranges; numbers there indicate **model-predicted limit crossings**, not literal
stable operating temperatures of an intact, powered ABS enclosure. Temperature-
dependent convection, shutdown, ABS softening and failure are not modeled.

## Interpretation and validation

At **40°C outdoor ambient**, both relays continuously energized and 25 mA
external load, the shaded screening gives:

| Average ESP32 current | Internal electrical heat | U3 junction estimate | C1/C9 screening envelope |
| ---: | ---: | ---: | ---: |
| 50 mA | 0.80-0.99 W | 57-80°C | 52-76°C |
| 100 mA | 1.08-1.34 W | 64-96°C | 57-87°C |
| 200 mA | 1.66-2.04 W | 78-125°C | 65-109°C |
| 345 mA continuous-TX stress | 2.50-3.07 W | 98-164°C | 76-139°C |

Temperatures are rounded to the nearest degree; threshold flags use unrounded values.
These are **ranges across assumptions, not guaranteed bounds**. Low average
loads in shade are less concerning, but the preferred 60°C capacitor target
is not assured. Even at 50 mA the capacitor screening crosses 70°C in some
shaded assumptions with both relays held on. Continuous high TX load can also exceed the
LDO's 125°C recommended junction maximum. Direct sun cannot be cleared.

Recommended priorities:

- Keep the enclosure shaded; do not rely on the breather for cooling.
- Establish real average current and use Wi-Fi power saving where practical.
- If sustained high activity is required, evaluate a 3.3 V switching regulator
  instead of dissipating `(5 - 3.3) * I` in U3, plus a deliberate heat path.
  Replacing U3 does not remove ESP32 heat and is not automatically sufficient.
- Verify the enclosure properties and compare the model with thermocouple
  measurements on U3, C1 and C9 during a hot-ambient enclosed-board soak.

Tests verify zero-power equilibrium, heat balance, rail power accounting,
solar energy accounting, monotonic behavior, input integration convergence,
all supply cases, CLI output and invalid inputs. **Tests validate the numerical
implementation, not the physical accuracy of the assumptions.**

## Independent reservoir cross-check

The following separate ngspice 47 circuit gives **15.0768 V minimum**, **21.1606 V
average**, and **0.201731 A RMS C1 current**. Python at its default resolution
returns 15.0771 V, 21.1565 V and 0.201523 A. The regression test retains those
reference values. This checks the bridge/reservoir integrator, not enclosure
thermal accuracy.

```spice
Independent thermal reservoir check
BLINE line 0 V=max(sqrt(2)*20*abs(sin(2*pi*50*time))-2.2,0)
RLINE line rect 3
SRECT rect bus rect bus IDEAL
.model IDEAL SW(Ron=1u Roff=1G Vt=0 Vh=0)
VMON bus cap 0
C1 cap 0 80u IC=26.0842712475
BLOAD bus 0 I=2.6/max(V(bus),1)
.options reltol=1e-5 abstol=1e-10
.tran 5u 300m 0 5u uic
.meas tran bus_min MIN v(bus) FROM=200m TO=300m
.meas tran bus_avg AVG v(bus) FROM=200m TO=300m
.meas tran cap_rms RMS i(VMON) FROM=200m TO=300m
.end
```

## Local sources

- `SOW.md:33`: PCB construction; `SOW.md:83`: supply envelope;
  `SOW.md:97`: 40°C outdoor and 60°C PCB environment targets;
  `SOW.md:116`: C1/C9 preferred 60°C and acceptance ceiling 70°C.
- `circuit.py:81` and `circuit.py:251`: fitted TLV75733PDYDR exposed-pad package.
- `datasheets/U3_TLV75733.md:135`: 125°C recommended junction limit;
  `:150`: package thermal metrics; `:184`: ground current.
- `datasheets/U1_LM5164.md:155`: LM5164 thermal metrics.
- `datasheets/U2_ESP32-C3-WROOM-02-N4.md:756`: current modes, including 345 mA TX;
  `:118`: module operating temperature is local ambient, not junction.
- `datasheets/BR1_ABS10A-13.md:87`: bridge forward drop.
- `datasheets/K1_G5V-1-DC5.md:49`: coil rating; `:81`: 70°C ambient maximum.
- `datasheets/C1_100ZLJ100M12.5X16.md:17`: capacitance, impedance and ripple rating.
- `datasheets/C9_25TRV220M8X10.5.md:107`: 220 µF/25 V, 0.15 ohm impedance.
- `datasheets/L1_SRN6045TA-470M.md:31`: 47 µH inductor identity.
