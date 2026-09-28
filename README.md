# FieldNode

FieldNode is a programmable low-voltage I/O board for sensing contacts and
controlling external equipment through a dry-contact relay. The R1 design
lives in `r1/`.

The R1 KiCad project is the editable implementation of the board. Python is a
readable electrical contract and checks that the hand-edited schematic still
implements the intended circuit.

![FieldNode R1 PCB routing with top, bottom, and internal power layers](images/stacked-routing.webp)

## R2 status

A two-relay R2 is under development on the
[R2 branch](https://github.com/leonardcser/fieldnode/tree/feature/r2-relay-expansion).
It is not a manufacturing-ready design: the new relay footprints still need
placement and routing, followed by zone refill, ERC/DRC, electrical testing,
and new manufacturing outputs. R1 remains the documented board here.

## Project commands

The R1 toolchain lives in `r1/`. Run every command from that directory:

```bash
cd r1
```

Install `just` and `uv`, then run `just` to list the supported workflows. The
most commonly used commands are:

```bash
just setup                 # Install the locked Python environment
just check                 # Circuit contract, ERC, DRC, and source checks
just sourcing              # Validate live LCSC stock and local metadata
just thermal               # Enclosure thermal screening and sensitivity report
just input-hold-up         # Input dips and capacitor reserve (requires ngspice)
just render                # Export top and bottom 3D previews
just schematic-pdf         # Export the hierarchical schematic PDF
just manufacture           # Build the bare-PCB and hand-assembly package
just manufacture-validate  # Validate the existing package without rebuilding
just release               # Full checks, fabrication package, and sourcing
just clean                 # Remove generated out/ files
```

Manufacturing outputs are generated under the gitignored `out/` directory. The
package includes bare-PCB fabrication Gerbers, separate PTH and NPTH drills, a
top-side solder-paste stencil Gerber, a complete LCSC shopping BOM that excludes
bare PCB test pads, checksums, and hand-assembly instructions. It intentionally
does not generate a PCBA BOM or pick-and-place file because the board is assembled
by hand.

## Power simulation

Open `r1/simulations/power/fieldnode-r1-power-sim.kicad_sch` and select
**Inspect > Simulator** to run the preconfigured bridge, LM5164 startup, and load-step
simulation. See `r1/simulations/power/README.md` for traces, validated results, model
limits, and the maximum-input case.

## Input dips and hold-up

Run `just input-hold-up` for an ngspice sweep of normal input ripple, brief
outages, voltage sags, and 100/220/470 µF reservoir capacitors. Reports and a
waveform plot are written under `out/input-hold-up/`. See
[`r1/simulations/input_hold_up.md`](r1/simulations/input_hold_up.md) for results and
assumptions. This estimates input-energy reserve until undervoltage lockout,
not output-rail regulation or ESP32 reset timing. Requires `ngspice` on PATH.

## Enclosure thermal screening

Run `just thermal` for a steady-state Python heat-flow model of the
AG110X80X45T enclosure with the M8 pressure-equalization breather. Results under
`out/thermal/` cover shaded/sunlit conditions, average ESP32 loads, relay states,
and uncertain cooling properties. See `r1/simulations/thermal.md` for assumptions
and limitations. This is a preliminary screening model, not a thermal sign-off.

## Firmware and applications

FieldNode R1 has an ESP32-C3-WROOM-02-N4 with 4 MB flash. GPIO4 drives its
single dry-contact relay, GPIO5 and GPIO6 read protected external inputs, and
GPIO7 drives the status LED. GPIO6 is wired for a local button, but its action
is chosen by the firmware. The board does not imply a particular relay pulse,
contact meaning, or Home Assistant entity. Configure safe output defaults and
validate the input polarity, boot behavior, and connected equipment for each
installation. The planned R2 second relay is not part of R1.

Application-specific firmware, wiring, credentials, device names, and
integrations belong with the deployment, not this hardware repository. Do not
publish credentials or generated firmware images, which can contain them.

**Boot-strapping hardware requirement:** ESP32-C3 download mode requires GPIO8
HIGH while GPIO9 (BOOT) is LOW at reset. R20 is a 10 kΩ pull-up from GPIO8
(U2 pad 7) to 3.3 V, separate from R17 on GPIO9 (U2 pad 8).

J5 and J6 use standard 2.54 mm straight male headers: 2x3 for programming
and 1x6 for development. R20 is fitted permanently for reliable download-mode
entry. Run `just check` before regenerating manufacturing outputs.

For first flashing, power through J1 and leave relay contacts disconnected from
the load. Use 3.3 V UART logic: adapter TX to J5 pin 3, adapter RX to J5 pin 5,
and ground to J5 pin 4. Leave J5 pin 2 disconnected. A generic TX/RX/GND adapter
requires manual download mode: hold BOOT, press and release RESET, then release
BOOT. See `SOW.md` for the ESP-Prog-2 connection and power limits.

After flashing, press RESET without BOOT to run the firmware. Test each input
and output with the external equipment disconnected before connecting it.
The relay contacts are for SELV circuits only, not mains; see the electrical
limits in `SOW.md`.

## Source ownership

- `r1/circuit.py` defines components, controlled BOM fields, and pin-to-net
  connectivity. It never writes a KiCad schematic or PCB.
- `r1/fieldnode-r1.kicad_sch` is the root schematic with separate Power Supply and
  Controller & I/O hierarchical sheets.
- `r1/fieldnode-r1-power.kicad_sch` contains the protected input, 5 V buck converter,
  3.3 V regulator, and power test points.
- `r1/fieldnode-r1-controller.kicad_sch` contains the ESP32, relay, protected inputs,
  indicators, and external interfaces.
- `r1/fieldnode-r1.kicad_pcb` contains the manually maintained placement, routing,
  zones, keepouts, and board graphics.

The production PCB is maintained directly in KiCad; no script regenerates it.

## Inspect and check connectivity

Install the locked environment and compare the Python contract with KiCad:

```bash
uv sync
uv run circuit.py check
```

The check exports the schematic to a temporary KiCad XML netlist. It compares
all physical references, values, footprints, controlled BOM fields, named nets,
and component-pin endpoints. It does not modify project files.

Print a compact, deterministic connectivity report:

```bash
uv run circuit.py connections
uv run circuit.py connections --output /tmp/fieldnode-r1-connections.txt
```

## Add or change a component

1. Describe the component, part metadata, and net connections in `circuit.py`.
2. Add or edit the corresponding symbol in KiCad's Schematic Editor. Preserve
   existing references and assign the footprint and controlled BOM fields.
3. Arrange and wire the schematic manually.
4. Run `uv run circuit.py check`. Resolve every reported difference.
5. Run ERC and save the schematic.
6. In PCB Editor, choose **Tools > Update PCB from Schematic** (`F8`) and review
   the proposed changes. Do not re-link or recreate all existing footprints for
   a normal incremental update.
7. Place only the new footprint, route it manually, refill zones, and run DRC.

KiCad's schematic update preserves existing footprint placement and unrelated
routing. Commit or back up the project before footprint replacements, component
deletions, reannotation, or substantial connectivity changes.

## Design checks

```bash
uv run circuit.py check
/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli sch erc \
  --exit-code-violations -o /tmp/fieldnode-r1-erc.rpt fieldnode-r1.kicad_sch
/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli pcb drc \
  --exit-code-violations -o /tmp/fieldnode-r1-drc.rpt fieldnode-r1.kicad_pcb
```

The current schematic baseline has no ERC errors and existing library-copy
warnings. Review KiCad reports when changing the design rather than assuming
all warnings are newly introduced.

## License

Released under the [MIT License](LICENSE).
