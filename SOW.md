# FieldNode R1 Statement of Work

## Purpose

Define the requirements, fixed decisions, boundaries, and acceptance checks for the FieldNode R1 programmable low-voltage I/O board. Its firmware and connected equipment are application-specific. The released KiCad project and generated BOM are the source of truth for individual component identities.

## R2 applicability (work in progress)

R1 remains unchanged. R2 inherits the fabrication, environment, sourcing,
SELV-only contact limits, and acceptance requirements below, with these differences:

- Two independently controlled, non-latching SPDT dry-contact relay outputs,
  each exposing NC, COM, and NO. Each coil uses a 3.3 V logic-level N-channel
  MOSFET, 100 ohm gate resistor, 100 kohm gate pulldown, flyback diode, and indicator.
- The second output is independently programmable. Neither relay is a
  safety-rated lockout. Power loss releases both relays; the connected
  equipment must remain safe in that state.
- Qualification shall cover zero, one, and two energized relays, including
  continuous energization of the second relay and simultaneous Wi-Fi activity.
  Each nominal 5 V coil draws 30 mA; allow additional indicator current and
  coil-resistance/temperature tolerances. Verify the auxiliary supply's
  remaining capacity rather than assuming its nominal voltage is sufficient.
- GPIO18 is allocated to the second relay. Native USB on GPIO18/19 is therefore
  unavailable; J5 UART programming and the existing development-header pins remain.
- The current R2 PCB is a placement/routing handoff, not a release: new footprints
  are outside the outline and unconnected. Existing routing and zone fills are
  preserved. Complete placement, routing, zone refill, ERC/DRC, electrical testing,
  and updated manufacturing outputs before fabrication.

## Deliverables

1. One assembled and tested FieldNode R1 controller PCB built from the released KiCad package.
2. One Espressif `ESP-PROG-2` USB-C programming and debugging tool for J5: [Mouser `356-ESP-PROG-2`](https://www.mouser.com/ProductDetail/Espressif-Systems/ESP-Prog-2?qs=HMhDvBYWqvPF20t9F8LmIA%3D%3D).
3. One optional Mean Well `GST18E24-P1J` fixed-Europlug 24 VDC, 0.75 A wall adapter: [manufacturer datasheet](https://www.meanwell.com/Upload/PDF/GST18E/GST18E-SPEC.PDF).

## Sourcing and assembly

- JLCPCB fabricates the bare PCB only; all SMT and through-hole components are assembled by hand.
- Every purchased component shall have a valid, buyable, stocked LCSC part number.
- Parts marked `HAND SMT` or `HAND THT` are fitted. Parts marked `HAND THT OPTIONAL` may be omitted when the development headers are not needed.
- Each controlled schematic component shall record its manufacturer, manufacturer part number, LCSC number where applicable, and hand-assembly method. This document does not duplicate the BOM.
- The release package shall include an LCSC shopping BOM and top-side stencil data, but no PCBA BOM or pick-and-place file.

## Product boundary

- One SPDT dry-contact relay output.
- Protected reed-switch and optional external-button inputs.
- The relay contacts supply no voltage; use only a compatible SELV control circuit.
- Power J1 only from a documented 24 VAC or 24 VDC supply within the specified input range. Do not assume an equipment terminal provides usable power without verifying its rating and function.
- Connect each relay only to a documented, compatible SELV control circuit. Verify the circuit's voltage, current, and behavior before wiring.
- Relay contacts are limited to SELV circuits: 30 VAC or 60 VDC maximum. Mains switching is not permitted.
- The PCB is installed inside a separate weatherproof enclosure; the bare PCB is not weatherproof.
- J5 UART and J6 power/GPIO development connectors remain. J7 programming pads are removed.

## PCB fabrication specification

| Option | Selection |
|---|---|
| Manufacturer | JLCPCB |
| PCB type | Rigid, four-layer |
| Finished size | 85 x 40 mm |
| Base material | Standard JLCPCB Grade-A FR-4; no special high-Tg material required |
| Finished thickness | 1.6 mm, standard manufacturer tolerance |
| Stackup | Standard JLCPCB 1.6 mm four-layer construction, nominally `JLC04161H-7628`; no controlled-impedance requirement |
| Outer copper | 1 oz, 0.035 mm nominal |
| Inner copper | 0.5 oz, 0.0152 mm nominal |
| Surface finish | Standard ENIG |
| Solder mask | Black, both sides |
| Silkscreen | White, both sides where present |
| Via treatment | Tented through-vias unless a footprint or test feature requires an exposed opening |
| Advanced vias | No microvias, blind vias, buried vias, filled vias, or capped vias |
| Electrical test | Manufacturer standard flying-probe or fixture test |

The order shall use JLCPCB's standard process options unless this table explicitly states otherwise. Manufacturer capability reference: [JLCPCB PCB Capabilities](https://jlcpcb.com/capabilities/pcb-capabilities). Nominal stackup reference: [JLCPCB Impedance and Stackup](https://jlcpcb.com/impedance).

## PCB design limits

These are project design limits, not the manufacturer's absolute minimum capabilities. They intentionally retain economical manufacturing margin.

| Rule | Project limit |
|---|---:|
| Minimum trace width | 0.20 mm |
| Preferred ordinary signal width | 0.25 mm |
| Minimum routed copper spacing | 0.20 mm |
| Preferred ordinary routed copper spacing | 0.25 mm |
| Package-specific copper spacing | 0.10 mm minimum where required by a controlled manufacturer land pattern |
| Standard signal via | 0.60 mm diameter, 0.30 mm finished drill |
| Component thermal-via exception | 0.50-0.60 mm diameter, 0.20 mm finished drill for U1, U2, and U3 |
| Power via | 0.80 mm diameter, 0.40 mm finished drill |
| Minimum via annular ring | 0.15 mm |
| Minimum hole-to-hole spacing | 0.25 mm |
| Minimum copper-to-routed-edge clearance | 0.50 mm |
| Relay-contact routed copper clearance | 1.00 mm minimum between RELAY_NC, RELAY_COM, or RELAY_NO and any other net outside controlled component land patterns; K1 pad spacing may use a tightly scoped 0.50 mm package exception |
| Minimum black solder-mask web | 0.13 mm |
| Minimum silkscreen-to-pad clearance | 0.15 mm |

The design shall not use JLCPCB's 0.15 mm drill option or vias below 0.45 mm diameter because those options can incur small-via surcharges. The U1, U2, and U3 thermal vias use 0.20 mm drills and 0.50-0.60 mm diameters, which remain outside that surcharge condition. Ordinary routing shall not use the package-specific 0.10 mm clearance exception. The KiCad project rules and netclasses shall enforce these limits.

## Optional wall adapter

- Install in a dry indoor location, such as inside the garage or a closed enclosure.
- Cut off the barrel plug and connect the cable to J1 using crimped ferrules.
- Provide cable strain relief at the controller enclosure.

## Electrical operating requirements

| Requirement | Specification |
|---|---|
| AC input | Nominal 24 VAC; 20-30 VAC continuous, 50 or 60 Hz |
| DC input | Nominal 24 VDC; 20-40 VDC continuous, polarity independent through the input bridge |
| Internal rails | Regulated 5 V and 3.3 V |
| Programming logic | 3.3 V UART logic through J5 |
| Relay output | Isolated SPDT dry contact for SELV circuits only: 30 VAC or 60 VDC maximum; 1 A maximum; 62.5 VA AC and 30 W DC maximum |

The relay limits form a combined operating envelope, not independent ratings. In particular, a 60 VDC resistive load is limited to 0.5 A by the 30 W switching-capacity limit. Inductive, capacitive, motor, solenoid, and lamp loads require additional derating and appropriate load-side suppression. Mains switching is prohibited.

The specified input limits are continuous operating limits, not transient or absolute-maximum ratings. Supplies below 20 VAC or 20 VDC are outside the qualified operating envelope. Acceptance testing shall exercise 20 VAC, 24 VAC, and 30 VAC at both 50 Hz and 60 Hz, plus 20 VDC, 24 VDC, and 40 VDC. Each test shall cover the ESP32 active with Wi-Fi traffic, the relay both released and energized, and the worst-case qualified board load.

## Environment

| Requirement | Specification |
|---|---|
| Installation | Outdoor, inside a sealed weatherproof plastic enclosure |
| Outdoor ambient | -15°C to +40°C |
| PCB operating range | -20°C to +60°C, including enclosure heating |
| Storage range | -40°C to +85°C, unpowered |
| Humidity | 5-95% RH, non-condensing at the PCB |
| Duty | Continuous, 24 hours per day |

- The bare PCB shall not be exposed to rain, spray, standing water, or outdoor contaminants.
- Use dry enclosure assembly and a qualified vent or serviceable desiccant to control condensation. Sustained PCB condensation is not qualified without selective conformal coating and additional testing.
- Keep metal, wiring, and enclosure features clear of the ESP32 antenna region.

## Service life

- Design for 10 years of continuous service within the specified limits.
- Expect longer service, including 20 years in typical dry and moderate conditions, but do not require it.
- Use 60°C as the preferred maximum operating temperature for C1 and C9. Keep both below 70°C as an absolute acceptance ceiling, and avoid frequent persistent flash writes.

## Programming connection

The ESP-Prog-2 provides fixed 3.3 V programming logic. J5 is an optional 2.54 mm pitch, 2x3 straight male header. It uses the ESP-Prog-2 six-pin Program-interface order while intentionally leaving the target-power pin disconnected. Use a cable or adapter with the matching pitch and verify pin 1 orientation.

| J5 pin | ESP-Prog-2 | Controller |
|---:|---|---|
| 1 | ESP_EN | ESP_EN |
| 2 | VDD | No connection |
| 3 | ESP_TXD | RX |
| 4 | GND | GND |
| 5 | ESP_RXD | TX |
| 6 | ESP_IO0 | ESP_BOOT / ESP32-C3 GPIO9 |

The controller shall be powered through its normal power input while programming. J5 pin 2 shall remain electrically unconnected, preventing the programmer from powering or backfeeding the controller. The ESP-Prog-2 shall control ESP_EN and ESP_BOOT for automatic bootloader entry and reset; the onboard BOOT and RESET buttons remain available for manual operation.

J6 is an optional 2.54 mm pitch, 1x6 straight male development header. GPIO0 and GPIO1 replace the removed sensor interface. GPIO2 and GPIO8 remain on the board with 10 kΩ pull-ups R19 and R20 to 3.3 V and are not exposed on J6. GPIO8 must be HIGH while GPIO9 (BOOT) is LOW at reset to enter UART/USB download mode. GPIO18 and GPIO19 remain unconnected for future use.

| J6 pin | Signal |
|---:|---|
| 1 | 3V3_OUT |
| 2 | GND |
| 3 | ESP32-C3 GPIO0 |
| 4 | ESP32-C3 GPIO1 |
| 5 | ESP32-C3 GPIO3 |
| 6 | ESP32-C3 GPIO10 |

J6 pin 1 is an output-only connection to the regulated 3.3 V rail for future low-power sensors and logic. Its external load is limited to 25 mA continuous. Power the controller through J1, never apply an external voltage to J6 pin 1, and never use J6 to back-power the controller. J6 remains unpopulated by default and may be hand-fitted for development.

## Acceptance contract

The design is ready for release when all checks pass:

- The editable KiCad schematic and PCB pass the reproducible project checks and output generation workflow.
- ERC has zero electrical errors. PCB DRC has zero electrical errors and zero unconnected items; reviewed local-library warnings may remain.
- Relay-contact routing passes the 1.00 mm clearance rule, and product labeling or installation documentation states the SELV-only voltage, current, and switched-power limits.
- Gerbers, drill files, stencil data, and the shopping BOM match the released KiCad revision and JLCPCB fabrication rules.
- Every purchased line has a valid, buyable LCSC source with sufficient stock for the intended build.
- Correct assembly polarity, orientation, part identity, soldering, and no visible contamination or damage.
- Stable 5 V and 3.3 V rails across the specified minimum, nominal, and maximum AC and DC test points, including worst-case qualified board load, active ESP32 Wi-Fi traffic, and the relay both released and energized.
- When supplied, the optional wall adapter powers the controller reliably and its cable is secured at the enclosure.
- Fuse, input protection, protected reed input, protected external button input, BOOT and RESET controls, LEDs, relay dry contacts, development header, and test points function as specified.
- ESP-Prog-2 automatically enters the serial bootloader, transfers firmware through J5, resets the ESP32-C3, and provides a serial console without powering or backfeeding the controller.
- Wi-Fi operates reliably with the PCB installed in the final plastic enclosure.
- Thermal testing demonstrates operation across the -20°C to +60°C PCB range, with C1 and C9 at or below the preferred 60°C target and always below the 70°C absolute acceptance ceiling.
- Firmware avoids frequent persistent flash writes.
