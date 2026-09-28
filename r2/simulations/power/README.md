# FieldNode R2 power simulation

This focused KiCad/ngspice schematic mirrors the production bridge rectifier and LM5164 5 V power stage without adding simulation metadata to the production schematic.

## Run in KiCad Simulator

1. Open `fieldnode-r2-power-sim.kicad_sch` in KiCad.
2. Select **Inspect > Simulator**.
3. The matching `fieldnode-r2-power-sim.wbk` workbook should load automatically. If it does not, open it from the Simulator's **File > Open Workbook** menu.
4. Click **Run/Stop Simulation**.

The workbook runs a 30 ms transient and preloads these oscilloscope-style traces:

- `V(/VIN_RECT)`: rectified input after the bridge
- `V(/VOUT_5V)`: regulated 5 V output
- `I(L1)`: inductor current
- `V(/PGOOD)`: power-good output

The load starts at 0 A, rises to 50 mA at 5.01 ms, steps to 400 mA at 10.01 ms, then to 466 mA at 20.01 ms to represent the baseline burst load plus both 30 mA relay coils and both 3 mA indicators. The combined 66 mA step is the simultaneous-switching stress case; independent 0/1/2-relay steady-state loads are covered by the thermal model. The Simulator console reports startup time, PGOOD timing, voltage extrema, short-window output ripple, and peak inductor current.

## Validated nominal result

KiCad's exported netlist was run with ngspice 47 using the workbook's transient settings:

| Measurement | Result |
| --- | ---: |
| 5 V startup to 4.75 V | 4.304 ms |
| PGOOD rising through 2.5 V | 4.234 ms |
| Rectified input, 10-30 ms | 19.823-26.624 V |
| 5 V output, 10-30 ms | 4.909-4.989 V |
| 400 mA step minimum | 4.931 V |
| 466 mA step minimum | 4.909 V |
| Output ripple at 50 mA | 16.6 mV peak-to-peak |
| Output ripple at 466 mA | 18.2 mV peak-to-peak |
| Peak inductor current | 0.706 A |
| Simulation runtime | 7.0 s |

These are model results, not guaranteed hardware limits.

## Maximum AC input

The default source is 20 VAC RMS at 50 Hz. For the 30 VAC maximum-input case, edit V1's simulation model and change `ampl=28.284` to `ampl=42.426`, then rerun. The validated maximum-input run produced 36.09-40.80 V at `VIN_RECT`, approximately 4.91 V minimum output, and approximately 0.75 A peak inductor current.

## Model scope and assumptions

The functional LM5164 model is intended for startup, regulation, approximate ripple, load steps, UVLO, current limiting, and PGOOD behavior. It is not valid for EMI, switch-edge ringing, thermal shutdown, quiescent current, or internal silicon timing.

The bridge diodes are approximate. R16 assumes 1 ohm of transformer and wiring resistance, so bridge inrush current is only meaningful after replacing R16 with the actual source impedance. Thermal behavior and surge-protection performance need separate analysis.

## Regenerate the schematic

`generate.py` is the source for the simulation schematic. From this directory on macOS:

```sh
KICAD_SYMBOL_DIR="/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols" \
  uv run --with kicad-sch-api python generate.py
```
