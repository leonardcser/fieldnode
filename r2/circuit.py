"""Define and verify the protected FieldNode R2 circuit contract."""

import argparse
import builtins
import json
import math
import os
import re
import subprocess
import tempfile
import urllib.request
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

KICAD_ROOT = Path("/Applications/KiCad/KiCad.app/Contents/SharedSupport")
for version in ("6", "7", "8", "9", "10"):
    os.environ[f"KICAD{version}_SYMBOL_DIR"] = str(KICAD_ROOT / "symbols")
    os.environ[f"KICAD{version}_FOOTPRINT_DIR"] = str(KICAD_ROOT / "footprints")
os.environ["KICAD_SYMBOL_DIR"] = str(KICAD_ROOT / "symbols")

PCB_VALUE_OVERRIDES = {}

from skidl import KICAD10, Net, Part, set_default_tool
from skidl.logger import stop_log_file_output

try:
    stop_log_file_output()
except FileNotFoundError:
    # Concurrent checks can race while SKiDL removes its shared startup log.
    pass
set_default_tool(KICAD10)


def part(library, name, *, ref, value=None):
    """Create a schematic part for later BOM qualification."""
    kwargs = {"ref": ref}
    if value is not None:
        kwargs["value"] = value
    return Part(library, name, **kwargs)


# Nominal 24 V input and fixed 5 V buck converter. The LM5164 values set
# 303 kHz, 5.00 V output, approximately 9.5 V UVLO turn-on with 8.9 V
# turn-off, and at least 12 mV Type-3 FB ripple throughout the operating range.
input_terminal = part("Connector_Generic", "Conn_01x02", ref="J1", value="20-30VAC / 20-40VDC")
input_fuse = part("Device", "Fuse", ref="F1", value="500mA 300VAC slow-blow")
bridge = part("FieldNodeR2", "ABS10A_13", ref="BR1", value="ABS10A-13, 1A 1000V")
input_tvs = part("Device", "D_Zener", ref="D1", value="SMCJ48A 48V 1500W")
input_bulk = part("Device", "C_Polarized", ref="C1", value="100uF 100V 105C")
input_ceramic_1 = part("Device", "C", ref="C2", value="2.2uF 100V X7R")
input_ceramic_2 = part("Device", "C", ref="C3", value="2.2uF 100V X7R")
buck = part("Regulator_Switching", "LM5164DDA", ref="U1", value="LM5164DDA 100V 1A")
# Two horizontal mirrors form an identity transform while locking orientation.
buck.symtx = "HH"
bootstrap_cap = part("Device", "C", ref="C4", value="2.2nF 50V C0G 5%")
ripple_filter_cap = part("Device", "C", ref="C5", value="2.2nF 50V C0G 5%")
ripple_coupling_cap = part("Device", "C", ref="C6", value="56pF 50V C0G")
buck_inductor = part("Device", "L", ref="L1", value="47uH 1.6A Irms 2.0A Isat")
feedback_top = part("Device", "R", ref="R1", value="453k 1%")
feedback_bottom = part("Device", "R", ref="R2", value="143k 1%")
output_cap_1 = part("Device", "C", ref="C7", value="22uF 25V X7R")
output_cap_2 = part("Device", "C", ref="C8", value="22uF 25V X7R")
output_bulk = part("Device", "C_Polarized", ref="C9", value="220uF 25V 105C")
ron_resistor = part("Device", "R", ref="R12", value="41.2k 1%")
uvlo_top = part("Device", "R", ref="R13", value="1M 1%")
uvlo_bottom = part("Device", "R", ref="R14", value="187k 0.1%")
ripple_resistor = part("Device", "R", ref="R15", value="210k 1%")
for component in (
    buck_inductor,
    feedback_top,
    feedback_bottom,
    ron_resistor,
    uvlo_top,
    uvlo_bottom,
    ripple_resistor,
):
    component.symtx = "R"

# Qualified 3.3 V supply and official controller module.
three_volt_regulator = part("Regulator_Linear", "TLV75733PDBV", ref="U3", value="TLV75733PDYDR")
regulator_input_cap = part("Device", "C", ref="C12", value="10uF 25V X7R")
regulator_output_cap = part("Device", "C", ref="C13", value="10uF 25V X7R")
esp32 = part("RF_Module", "ESP32-C3-WROOM-02", ref="U2", value="ESP32-C3-WROOM-02-N4")
esp32_bulk = part("Device", "C", ref="C14", value="22uF 25V X7R")
esp32_decoupling = part("Device", "C", ref="C15", value="100nF 16V X7R")
enable_pullup = part("Device", "R", ref="R16", value="10k 1%")
enable_cap = part("Device", "C", ref="C16", value="1uF 16V X7R")
reset_button = part("Switch", "SW_Push", ref="SW1", value="RESET")
boot_pullup = part("Device", "R", ref="R17", value="10k 1%")
boot_button = part("Switch", "SW_Push", ref="SW2", value="BOOT")
gpio2_pullup = part("Device", "R", ref="R19", value="10k 1%")
gpio8_pullup = part("Device", "R", ref="R20", value="10k 1%")

# Two independent SPDT relay outputs with identical MOSFET drivers.
relay_2 = part("Relay", "G5V-1", ref="K2", value="G5V-1-DC5")
relay_2_flyback = part("Device", "D_Schottky", ref="D8", value="SS14")
relay_2_mosfet = part("Transistor_FET", "AO3400A", ref="Q2", value="AO3400A")
gate_2_resistor = part("Device", "R", ref="R21", value="100R")
gate_2_pulldown = part("Device", "R", ref="R22", value="100k")
relay_2_led_resistor = part("Device", "R", ref="R23", value="1k")
relay_2_led = part("Device", "LED", ref="D9", value="RELAY YELLOW")
relay_2_terminal = part("Connector_Generic", "Conn_01x03", ref="J4", value="NC / COM / NO")

# Trigger relay output and indication.
relay = part("Relay", "G5V-1", ref="K1", value="G5V-1-DC5")
relay_flyback = part("Device", "D_Schottky", ref="D2", value="SS14")
relay_mosfet = part("Transistor_FET", "AO3400A", ref="Q1", value="AO3400A")
gate_resistor = part("Device", "R", ref="R3", value="100R")
gate_pulldown = part("Device", "R", ref="R4", value="100k")
relay_led_resistor = part("Device", "R", ref="R5", value="1k")
relay_led = part("Device", "LED", ref="D3", value="RELAY YELLOW")
relay_terminal = part("Connector_Generic", "Conn_01x03", ref="J2", value="NC / COM / NO")

# Protected reed-switch and external-button inputs.
contact_terminal = part(
    "Connector_Generic",
    "Conn_01x04",
    ref="J3",
    value="REED / GND / BUTTON / GND",
)
reed_series = part("Device", "R", ref="R6", value="1k")
reed_pullup = part("Device", "R", ref="R7", value="4.7k")
reed_filter = part("Device", "C", ref="C10", value="470nF")
reed_esd = part("Device", "D_TVS", ref="D4", value="CDSOD323-T03SC")

# Protected external button input.
button_series = part("Device", "R", ref="R8", value="1k")
button_pullup = part("Device", "R", ref="R9", value="4.7k")
button_filter = part("Device", "C", ref="C11", value="470nF")
button_esd = part("Device", "D_TVS", ref="D5", value="CDSOD323-T03SC")

# Dedicated power and programmable status indicators, debug, and measurement points.
status_resistor = part("Device", "R", ref="R10", value="680R")
status_led = part("Device", "LED", ref="D6", value="STATUS BLUE")
power_led_resistor = part("Device", "R", ref="R18", value="1k")
power_led = part("Device", "LED", ref="D7", value="POWER GREEN")
program_header = part(
    "Connector_Generic",
    "Conn_02x03_Odd_Even",
    ref="J5",
    value="ESP-PROG-2 EN / NC / RX / GND / TX / BOOT",
)
spare_gpio_header = part(
    "Connector_Generic",
    "Conn_01x06",
    ref="J6",
    value="3V3_OUT / GND / GPIO0 / GPIO1 / GPIO3 / GPIO10",
)
power_good_pullup = part("Device", "R", ref="R11", value="47k")
for component in (
    input_fuse,
    gate_resistor,
    gate_pulldown,
    relay_led_resistor,
    reed_series,
    reed_pullup,
    button_series,
    button_pullup,
    status_resistor,
    power_led_resistor,
    power_good_pullup,
    enable_pullup,
    boot_pullup,
    gpio2_pullup,
    gpio8_pullup,
):
    component.symtx = "R"
for component in (
    input_bulk,
    input_ceramic_1,
    input_ceramic_2,
    bootstrap_cap,
    ripple_filter_cap,
    ripple_coupling_cap,
    output_cap_1,
    output_cap_2,
    output_bulk,
    regulator_input_cap,
    regulator_output_cap,
    esp32_bulk,
    esp32_decoupling,
    enable_cap,
    reed_filter,
    button_filter,
):
    component.symtx = "HH"

test_points = {
    "TP1": part("Connector", "TestPoint", ref="TP1", value="5V"),
    "TP2": part("Connector", "TestPoint", ref="TP2", value="3V3"),
    "TP3": part("Connector", "TestPoint", ref="TP3", value="GND"),
    "TP5": part("Connector", "TestPoint", ref="TP5", value="COIL_LOW_1"),
    "TP6": part("Connector", "TestPoint", ref="TP6", value="COIL_LOW_2"),
    "TP7": part("Connector", "TestPoint", ref="TP7", value="REED"),
    "TP8": part("Connector", "TestPoint", ref="TP8", value="BUTTON"),
    "TP4": part("Connector", "TestPoint", ref="TP4", value="PGOOD"),
}


def specify(component, footprint, manufacturer, mpn, *, lcsc="", assembly="HAND SMT"):
    """Attach the controlled BOM identity used for sourcing and assembly."""
    component.footprint = footprint
    component.fields.update(
        {
            "Manufacturer": manufacturer,
            "MPN": mpn,
            "LCSC": lcsc,
            "Assembly": assembly,
        }
    )


# Controlled sourcing and hand-assembly choices. Every purchased part has an
# exact LCSC ordering code; optional headers are identified separately.
specify(
    input_terminal,
    "TerminalBlock_Phoenix:TerminalBlock_Phoenix_PT-1,5-2-3.5-H_1x02_P3.50mm_Horizontal",
    "DORABO",
    "DB125-3.5-2P-GN-S",
    lcsc="C466970",
    assembly="HAND THT",
)
specify(
    input_fuse,
    "FieldNodeR2:Fuse_Reomax_SST_6125",
    "Reomax",
    "SST0500",
    lcsc="C2762417",
)
specify(bridge, "FieldNodeR2:Diode_Bridge_DI_SOPA-4", "Diodes Incorporated", "ABS10A-13", lcsc="C442622")
specify(input_tvs, "Diode_SMD:D_SMC", "Littelfuse", "SMCJ48A", lcsc="C151286")
specify(
    input_bulk,
    "FieldNodeR2:CP_Radial_D12.5mm_H16.0mm_P5.00mm",
    "Rubycon",
    "100ZLJ100M12.5X16",
    lcsc="C5110675",
    assembly="HAND THT",
)
specify(input_ceramic_1, "Capacitor_SMD:C_1210_3225Metric", "Murata", "GRM32ER72A225KA35L", lcsc="C86054")
specify(input_ceramic_2, "Capacitor_SMD:C_1210_3225Metric", "Murata", "GRM32ER72A225KA35L", lcsc="C86054")
specify(buck, "FieldNodeR2:Texas_DDA0008B_PowerPAD_SOIC-8", "Texas Instruments", "LM5164DDAR", lcsc="C477928")
specify(bootstrap_cap, "Capacitor_SMD:C_0603_1608Metric", "Samsung Electro-Mechanics", "CL10C222JB8NNNC", lcsc="C33353")
specify(ripple_filter_cap, "Capacitor_SMD:C_0603_1608Metric", "Samsung Electro-Mechanics", "CL10C222JB8NNNC", lcsc="C33353")
specify(ripple_coupling_cap, "Capacitor_SMD:C_0603_1608Metric", "Yageo", "CC0603JRNPO9BN560", lcsc="C107053")
specify(
    buck_inductor,
    "Inductor_SMD:L_Bourns_SRN6045TA",
    "Bourns",
    "SRN6045TA-470M",
    lcsc="C5151734",
)
specify(output_cap_1, "Capacitor_SMD:C_1210_3225Metric", "Samsung Electro-Mechanics", "CL32B226KAJNNNE", lcsc="C309062")
specify(output_cap_2, "Capacitor_SMD:C_1210_3225Metric", "Samsung Electro-Mechanics", "CL32B226KAJNNNE", lcsc="C309062")
specify(
    output_bulk,
    "Capacitor_SMD:CP_Elec_8x10.5",
    "Rubycon",
    "25TRV220M8X10.5",
    lcsc="C1845415",
)

specify(three_volt_regulator, "FieldNodeR2:Texas_DYD0005A_SOT-23-5_EP", "Texas Instruments", "TLV75733PDYDR", lcsc="C22399950")
for component in (regulator_input_cap, regulator_output_cap):
    specify(component, "Capacitor_SMD:C_1206_3216Metric", "Samsung Electro-Mechanics", "CL31B106KAHNNNE", lcsc="C14860")
specify(esp32, "FieldNodeR2:ESP32-C3-WROOM-02_EdgeMount", "Espressif Systems", "ESP32-C3-WROOM-02-N4", lcsc="C2934560")
specify(esp32_bulk, "Capacitor_SMD:C_1210_3225Metric", "Samsung Electro-Mechanics", "CL32B226KAJNNNE", lcsc="C309062")
specify(esp32_decoupling, "Capacitor_SMD:C_0603_1608Metric", "Yageo", "CC0603KRX7R9BB104", lcsc="C14663")
for component in (reed_filter, button_filter):
    specify(component, "Capacitor_SMD:C_0603_1608Metric", "Yageo", "CC0603KRX7R9BB474", lcsc="C513577")
specify(enable_cap, "Capacitor_SMD:C_0603_1608Metric", "Yageo", "CC0603KRX7R7BB105", lcsc="C106248")

specify(
    relay,
    "Relay_THT:Relay_SPDT_Omron_G5V-1",
    "Omron",
    "G5V-1 DC5",
    lcsc="C28695",
    assembly="HAND THT",
)
specify(relay_flyback, "Diode_SMD:D_SMA", "MDD", "SS14", lcsc="C2480")
specify(relay_mosfet, "Package_TO_SOT_SMD:SOT-23", "Alpha & Omega Semiconductor", "AO3400A", lcsc="C20917")
specify(relay_led, "LED_SMD:LED_0805_2012Metric", "Lite-On", "LTST-C171KSKT", lcsc="C284933")
specify(status_led, "LED_SMD:LED_0805_2012Metric", "Lite-On", "LTST-C171TBKT", lcsc="C98225")
specify(power_led, "LED_SMD:LED_0805_2012Metric", "Lite-On", "LTST-C171KGKT", lcsc="C98224")
specify(reed_esd, "FieldNodeR2:Diode_Bourns_CDSOD323-TxxSC", "Bourns", "CDSOD323-T03SC", lcsc="C840638")
specify(button_esd, "FieldNodeR2:Diode_Bourns_CDSOD323-TxxSC", "Bourns", "CDSOD323-T03SC", lcsc="C840638")
for component in (reset_button, boot_button):
    specify(
        component,
        "FieldNodeR2:SW_XUNPU_TS-1088-AR02016",
        "XUNPU",
        "TS-1088-AR02016",
        lcsc="C720477",
    )

specify(
    relay_terminal,
    "TerminalBlock_Phoenix:TerminalBlock_Phoenix_PT-1,5-3-3.5-H_1x03_P3.50mm_Horizontal",
    "DORABO",
    "DB125-3.5-3P-GN-S",
    lcsc="C466971",
    assembly="HAND THT",
)
specify(
    contact_terminal,
    "TerminalBlock_Phoenix:TerminalBlock_Phoenix_PT-1,5-4-3.5-H_1x04_P3.50mm_Horizontal",
    "DORABO",
    "DB125-3.5-4P-GN-S",
    lcsc="C2757925",
    assembly="HAND THT",
)
specify(
    program_header,
    "Connector_PinHeader_2.54mm:PinHeader_2x03_P2.54mm_Vertical",
    "BOOMELE(Boom Precision Elec)",
    "2.54-2*3PPin",
    lcsc="C65114",
    assembly="HAND THT OPTIONAL",
)
specify(
    spare_gpio_header,
    "Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical",
    "BOOMELE(Boom Precision Elec)",
    "2.54-1x6PStraight pin",
    lcsc="C37208",
    assembly="HAND THT OPTIONAL",
)
for component in test_points.values():
    specify(component, "TestPoint:TestPoint_Pad_D1.5mm", "PCB", "BARE COPPER TEST PAD", assembly="PCB FEATURE")

resistor_specs_0603 = {
    feedback_top: ("Yageo", "RC0603FR-07453KL", "C273765"),
    feedback_bottom: ("UNI-ROYAL(Uniroyal Elec)", "0603WAF1433T5E", "C22877"),
    gate_resistor: ("UNI-ROYAL(Uniroyal Elec)", "0603WAF1000T5E", "C22775"),
    gate_pulldown: ("UNI-ROYAL(Uniroyal Elec)", "0603WAF1003T5E", "C25803"),
    relay_led_resistor: ("UNI-ROYAL(Uniroyal Elec)", "0603WAF1001T5E", "C21190"),
    reed_series: ("UNI-ROYAL(Uniroyal Elec)", "0603WAF1001T5E", "C21190"),
    reed_pullup: ("UNI-ROYAL(Uniroyal Elec)", "0603WAF4701T5E", "C23162"),
    button_series: ("UNI-ROYAL(Uniroyal Elec)", "0603WAF1001T5E", "C21190"),
    button_pullup: ("UNI-ROYAL(Uniroyal Elec)", "0603WAF4701T5E", "C23162"),
    status_resistor: ("UNI-ROYAL(Uniroyal Elec)", "0603WAF6800T5E", "C23228"),
    power_led_resistor: ("UNI-ROYAL(Uniroyal Elec)", "0603WAF1001T5E", "C21190"),
    power_good_pullup: ("UNI-ROYAL(Uniroyal Elec)", "0603WAF4702T5E", "C25819"),
    enable_pullup: ("UNI-ROYAL(Uniroyal Elec)", "0603WAF1002T5E", "C25804"),
    boot_pullup: ("UNI-ROYAL(Uniroyal Elec)", "0603WAF1002T5E", "C25804"),
    gpio2_pullup: ("UNI-ROYAL(Uniroyal Elec)", "0603WAF1002T5E", "C25804"),
    gpio8_pullup: ("UNI-ROYAL(Uniroyal Elec)", "0603WAF1002T5E", "C25804"),
}
for component, (manufacturer, mpn, lcsc) in resistor_specs_0603.items():
    specify(component, "Resistor_SMD:R_0603_1608Metric", manufacturer, mpn, lcsc=lcsc)

resistor_specs_0805 = {
    ron_resistor: ("Viking Tech", "ARG05FTC4122", "C218571"),
    uvlo_top: ("UNI-ROYAL(Uniroyal Elec)", "0805W8F1004T5E", "C17514"),
    uvlo_bottom: ("Yageo", "RT0805BRD07187KL", "C865235"),
    ripple_resistor: ("Yageo", "RC0805FR-07210KL", "C276300"),
}
for component, (manufacturer, mpn, lcsc) in resistor_specs_0805.items():
    specify(component, "Resistor_SMD:R_0805_2012Metric", manufacturer, mpn, lcsc=lcsc)

# Reuse the same qualified parts for both relay channels.
for component, source in (
    (relay_2, relay),
    (relay_2_flyback, relay_flyback),
    (relay_2_mosfet, relay_mosfet),
    (gate_2_resistor, gate_resistor),
    (gate_2_pulldown, gate_pulldown),
    (relay_2_led_resistor, relay_led_resistor),
    (relay_2_led, relay_led),
    (relay_2_terminal, relay_terminal),
):
    specify(
        component, source.footprint, source.fields["Manufacturer"],
        source.fields["MPN"], lcsc=source.fields["LCSC"],
        assembly=source.fields["Assembly"],
    )

# Named nets keep functional blocks readable and make intended test nodes explicit.
input_leg_1 = Net("INPUT_LEG_1")
input_leg_2 = Net("INPUT_LEG_2")
ac_fused = Net("AC_FUSED")
hv = Net("HV")
ground = Net("GND")
uvlo = Net("UVLO")
five_volts = Net("+5V")
three_volts = Net("+3V3")
switch_node = Net("SW")
bootstrap = Net("BOOT")
ron = Net("RON")
ripple_ramp = Net("RIPPLE_RAMP")
feedback = Net("FB")
power_good = Net("PGOOD")
relay_gpio = Net("RELAY_GPIO")
relay_gate = Net("GATE")
relay_low = Net("COIL_LOW_1")
relay_led_node = Net("RELAY_LED")
reed_external = Net("REED_EXT")
reed_sense = Net("REED")
button_external = Net("BTN_EXT")
button_sense = Net("BUTTON")
status_gpio = Net("STATUS")
status_led_node = Net("STATUS_LED")
power_led_node = Net("POWER_LED")
tx = Net("TX")
rx = Net("RX")
esp_enable = Net("ESP_EN")
esp_boot = Net("ESP_BOOT")
gpio2_strap = Net("GPIO2_STRAP")
gpio8_strap = Net("GPIO8_STRAP")
spare_gpio_nets = [Net(f"SPARE_GPIO{gpio}") for gpio in (0, 1, 3, 10)]
relay_nc = Net("RELAY_NC")
relay_com = Net("RELAY_COM")
relay_no = Net("RELAY_NO")

input_leg_1 += input_terminal[1], input_fuse[1]
input_leg_2 += input_terminal[2], bridge[4]
ac_fused += input_fuse[2], bridge[2]
hv += bridge[1], input_tvs["K"], input_bulk[1], input_ceramic_1[1], input_ceramic_2[1], buck["VIN"], uvlo_top[1]
ground += bridge[3], input_tvs["A"], input_bulk[2], input_ceramic_1[2], input_ceramic_2[2]
ground += buck["GND"], buck["EP"], ron_resistor[2], uvlo_bottom[2]
uvlo += uvlo_top[2], uvlo_bottom[1], buck["EN/UVLO"]
switch_node += buck["SW"], bootstrap_cap[2], buck_inductor[1], ripple_resistor[1]
bootstrap += bootstrap_cap[1], buck["BST"]
ron += buck["RON"], ron_resistor[1]
ripple_ramp += ripple_resistor[2], ripple_filter_cap[1], ripple_coupling_cap[1]
five_volts += buck_inductor[2], ripple_filter_cap[2], feedback_top[1], output_cap_1[1], output_cap_2[1], output_bulk[1]
feedback += ripple_coupling_cap[2], feedback_top[2], feedback_bottom[1], buck["FB"]
ground += feedback_bottom[2], output_cap_1[2], output_cap_2[2], output_bulk[2]
five_volts += power_good_pullup[1]
power_good += power_good_pullup[2], buck["PGOOD"], test_points["TP4"][1]

five_volts += (
    three_volt_regulator["IN"],
    three_volt_regulator["EN"],
    regulator_input_cap[1],
    relay[2],
    relay_flyback["K"],
    relay_led_resistor[1],
    test_points["TP1"][1],
)
three_volts += (
    three_volt_regulator["OUT"],
    regulator_output_cap[1],
    esp32["3V3"],
    esp32_bulk[1],
    esp32_decoupling[1],
    enable_pullup[1],
    boot_pullup[1],
    gpio2_pullup[1],
    gpio8_pullup[1],
    reed_pullup[1],
    button_pullup[1],
    power_led_resistor[1],
    test_points["TP2"][1],
)
ground += (
    three_volt_regulator["GND"],
    regulator_input_cap[2],
    regulator_output_cap[2],
    esp32["GND"],
    esp32_bulk[2],
    esp32_decoupling[2],
    enable_cap[2],
    reset_button[2],
    boot_button[2],
    test_points["TP3"][1],
)
esp_enable += esp32["EN"], enable_pullup[2], enable_cap[1], reset_button[1]
esp_boot += esp32["IO9"], boot_pullup[2], boot_button[1]

relay_gpio += esp32["IO4"], gate_resistor[1]
relay_gate += gate_resistor[2], gate_pulldown[1], relay_mosfet["G"]
ground += gate_pulldown[2], relay_mosfet["S"]
relay_low += relay_mosfet["D"], relay[9], relay_flyback["A"], relay_led["K"], test_points["TP5"][1]
relay_led_node += relay_led_resistor[2], relay_led["A"]
relay_nc += relay[1], relay_terminal[1]
relay_com += relay[5], relay[6], relay_terminal[2]
relay_no += relay[10], relay_terminal[3]

# GPIO18 is not a boot strap; using it for relay 2 reserves it from USB D-.
relay_2_gpio = Net("RELAY2_GPIO")
relay_2_gate = Net("RELAY2_GATE")
relay_2_low = Net("COIL_LOW_2")
relay_2_led_node = Net("RELAY2_LED")
relay_2_nc = Net("RELAY2_NC")
relay_2_com = Net("RELAY2_COM")
relay_2_no = Net("RELAY2_NO")
relay_2_gpio += esp32["IO18"], gate_2_resistor[1]
relay_2_gate += gate_2_resistor[2], gate_2_pulldown[1], relay_2_mosfet["G"]
ground += gate_2_pulldown[2], relay_2_mosfet["S"]
five_volts += relay_2[2], relay_2_flyback["K"], relay_2_led_resistor[1]
relay_2_low += relay_2_mosfet["D"], relay_2[9], relay_2_flyback["A"], relay_2_led["K"], test_points["TP6"][1]
relay_2_led_node += relay_2_led_resistor[2], relay_2_led["A"]
relay_2_nc += relay_2[1], relay_2_terminal[1]
relay_2_com += relay_2[5], relay_2[6], relay_2_terminal[2]
relay_2_no += relay_2[10], relay_2_terminal[3]

reed_external += contact_terminal[1], reed_series[1], reed_esd[1]
ground += contact_terminal[2], reed_esd[2]
reed_sense += reed_series[2], reed_pullup[2], reed_filter[1], esp32["IO5"], test_points["TP7"][1]
ground += reed_filter[2]

button_external += contact_terminal[3], button_series[1], button_esd[1]
ground += contact_terminal[4], button_esd[2]
button_sense += button_series[2], button_pullup[2], button_filter[1], esp32["IO6"], test_points["TP8"][1]
ground += button_filter[2]

status_gpio += esp32["IO7"], status_resistor[1]
status_led_node += status_resistor[2], status_led["A"]
power_led_node += power_led_resistor[2], power_led["A"]
ground += status_led["K"], power_led["K"]
tx += esp32["IO21/TXD"], program_header[5]
rx += esp32["IO20/RXD"], program_header[3]
ground += program_header[4]
esp_enable += program_header[1]
esp_boot += program_header[6]
program_header[2].do_erc = False

# GPIO8 must be high when GPIO9 is low at reset to select download mode.
# Keep both straps pulled high and expose four unrestricted development GPIOs.
gpio2_strap += esp32["IO2"], gpio2_pullup[2]
gpio8_strap += esp32["IO8"], gpio8_pullup[2]
three_volts += spare_gpio_header[1]
ground += spare_gpio_header[2]
for pin_number, (gpio, net) in enumerate(
    zip((0, 1, 3, 10), spare_gpio_nets, strict=True),
    start=3,
):
    net += esp32[f"IO{gpio}"], spare_gpio_header[pin_number]

# Add power flags because the bridge output and ground return are passive.
hv_flag = part("power", "PWR_FLAG", ref="#FLG01")
gnd_flag = part("power", "PWR_FLAG", ref="#FLG02")
five_volt_flag = part("power", "PWR_FLAG", ref="#FLG03")
hv += hv_flag[1]
ground += gnd_flag[1]
five_volts += five_volt_flag[1]

for net in list(globals().values()):
    if isinstance(net, Net):
        net.stub = True
for net in spare_gpio_nets:
    net.stub = True


PROJECT = Path(__file__).resolve().parent
SCHEMATIC_PATH = PROJECT / "fieldnode-r2.kicad_sch"
KICAD_CLI = KICAD_ROOT.parent / "MacOS" / "kicad-cli"
CHECKED_FIELDS = ("Manufacturer", "MPN", "LCSC", "Assembly")
OPTIONAL_NET_NAMES = frozenset({"BOOT", "POWER_LED", "RON", "STATUS_LED", "UVLO"})


def contract_components():
    """Return physical components keyed by their stable reference."""
    return {
        component.ref: component
        for component in builtins.default_circuit.parts
        if not component.ref.startswith("#")
    }


def contract_nets():
    """Return named contract nets as sets of component-pin endpoints."""
    nets = {}
    for net in builtins.default_circuit.nets:
        endpoints = {
            (pin.part.ref, str(pin.num))
            for pin in net.pins
            if not pin.part.ref.startswith("#")
        }
        if endpoints:
            nets[net.name] = endpoints
    return nets


def export_kicad_netlist(schematic_path):
    """Export a KiCad XML netlist without changing project files."""
    with tempfile.NamedTemporaryFile(suffix=".net.xml") as temporary_file:
        subprocess.run(
            [
                str(KICAD_CLI),
                "sch",
                "export",
                "netlist",
                "--format",
                "kicadxml",
                "-o",
                temporary_file.name,
                str(schematic_path),
            ],
            check=True,
        )
        return ET.parse(temporary_file.name).getroot()


def kicad_components(root):
    """Return component values, footprints, and controlled fields from KiCad."""
    components = {}
    for element in root.findall("./components/comp"):
        fields = {
            field.attrib["name"]: field.text or ""
            for field in element.findall("./fields/field")
        }
        components[element.attrib["ref"]] = {
            "value": element.findtext("value") or "",
            "footprint": element.findtext("footprint") or "",
            "datasheet": element.findtext("datasheet") or "",
            "fields": fields,
        }
    return components


def kicad_nets(root, contract_net_names):
    """Return named KiCad nets, excluding intentionally unconnected pins."""
    nets = {}
    for element in root.findall("./nets/net"):
        name = element.attrib["name"]
        if name.startswith("unconnected-"):
            continue
        local_name = name.rsplit("/", 1)[-1]
        if name.startswith("/") and local_name in contract_net_names:
            name = local_name
        endpoints = {
            (node.attrib["ref"], node.attrib["pin"])
            for node in element.findall("node")
            if not node.attrib["ref"].startswith("#")
        }
        nets.setdefault(name, set()).update(endpoints)
    return nets


def match_unnamed_nets(actual_nets, expected_nets):
    """Match intentionally unlabeled local nets by their component endpoints."""
    actual_nets = dict(actual_nets)
    for expected_name in sorted(OPTIONAL_NET_NAMES):
        if expected_name in actual_nets:
            continue
        expected_endpoints = expected_nets[expected_name]
        matches = [
            actual_name
            for actual_name, actual_endpoints in actual_nets.items()
            if (actual_name.startswith("Net-(") or "/Net-(" in actual_name)
            and actual_endpoints == expected_endpoints
        ]
        if len(matches) == 1:
            actual_nets[expected_name] = actual_nets.pop(matches[0])
    return actual_nets


def endpoint_list(endpoints):
    return ", ".join(f"{ref}.{pin}" for ref, pin in sorted(endpoints))


def check_contract(schematic_path):
    """Check that the hand-edited KiCad schematic implements this contract."""
    root = export_kicad_netlist(schematic_path)
    expected_components = contract_components()
    actual_components = kicad_components(root)
    expected_nets = contract_nets()
    actual_nets = match_unnamed_nets(kicad_nets(root, expected_nets), expected_nets)
    errors = []

    missing_components = expected_components.keys() - actual_components.keys()
    extra_components = actual_components.keys() - expected_components.keys()
    if missing_components:
        errors.append(f"Missing KiCad components: {', '.join(sorted(missing_components))}")
    if extra_components:
        errors.append(f"Extra KiCad components: {', '.join(sorted(extra_components))}")

    for ref in sorted(expected_components.keys() & actual_components.keys()):
        expected = expected_components[ref]
        actual = actual_components[ref]
        for attribute in ("value", "footprint"):
            expected_value = str(getattr(expected, attribute) or "")
            if expected_value != actual[attribute]:
                errors.append(
                    f"{ref} {attribute}: Python={expected_value!r}, "
                    f"KiCad={actual[attribute]!r}"
                )
        for field in CHECKED_FIELDS:
            expected_value = str(expected.fields.get(field, "") or "")
            actual_value = actual["fields"].get(field, "")
            if expected_value != actual_value:
                errors.append(
                    f"{ref} {field}: Python={expected_value!r}, KiCad={actual_value!r}"
                )

    missing_nets = expected_nets.keys() - actual_nets.keys()
    extra_nets = actual_nets.keys() - expected_nets.keys()
    if missing_nets:
        errors.append(f"Missing KiCad nets: {', '.join(sorted(missing_nets))}")
    if extra_nets:
        errors.append(f"Extra KiCad nets: {', '.join(sorted(extra_nets))}")

    for name in sorted(expected_nets.keys() & actual_nets.keys()):
        missing_endpoints = expected_nets[name] - actual_nets[name]
        extra_endpoints = actual_nets[name] - expected_nets[name]
        if missing_endpoints:
            errors.append(f"{name} missing: {endpoint_list(missing_endpoints)}")
        if extra_endpoints:
            errors.append(f"{name} extra: {endpoint_list(extra_endpoints)}")

    if errors:
        print("Circuit contract does not match the KiCad schematic:\n")
        for error in errors:
            print(f"- {error}")
        return False

    print(f"Components:   OK, {len(expected_components)} matched")
    print(
        f"Connectivity: OK, {len(expected_nets)} nets matched "
        f"({len(OPTIONAL_NET_NAMES)} may be anonymous)"
    )
    print(f"BOM fields:   OK, {', '.join(CHECKED_FIELDS)} matched")
    return True


JLCPCB_SEARCH_URL = (
    "https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/"
    "smtGood/selectSmtComponentList/v2"
)
JLCPCB_HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json, text/plain, */*",
    "Content-Type": "application/json",
    "Origin": "https://jlcpcb.com",
    "Referer": "https://jlcpcb.com/parts",
}
MANUFACTURER_ALIASES = {
    "alphaomegasemiconductor": {"aos"},
    "diodesincorporated": {"diodes"},
    "koaspeerelectronics": {"koa", "koaspeerelec"},
    "texasinstruments": {"ti"},
}


def normalized_name(value):
    """Normalize catalog names without weakening exact MPN checks."""
    return re.sub(r"[^a-z0-9]", "", value.casefold())


def manufacturer_matches(expected, actual):
    """Accept known catalog abbreviations while rejecting a different maker."""
    expected_name = normalized_name(expected)
    actual_name = normalized_name(actual)
    return (
        expected_name == actual_name
        or expected_name in actual_name
        or (len(actual_name) >= 4 and actual_name in expected_name)
        or actual_name in MANUFACTURER_ALIASES.get(expected_name, set())
    )


def package_matches(footprint, catalog_package):
    """Check package tokens that map unambiguously between KiCad and JLCPCB."""
    package = catalog_package.upper()
    for token in ("0201", "0402", "0603", "0805", "1206", "1210"):
        if re.search(rf"(?:^|[_:]){token}(?:_|$)", footprint.upper()):
            return token in package
    aliases = {
        "SOD-882": ("SOD-882", "DFN1006-2"),
        "D_SMA": ("SMA",),
        "D_SMC": ("SMC", "DO-214AB"),
        "SOT-23": ("SOT-23", "SOT23"),
    }
    for footprint_token, catalog_tokens in aliases.items():
        if footprint_token in footprint:
            return any(token in package for token in catalog_tokens)
    return bool(catalog_package)


def query_jlcpcb_part(code):
    """Return the exact live JLCPCB catalog entry for one LCSC code."""
    payload = json.dumps(
        {"keyword": code, "currentPage": 1, "pageSize": 10}
    ).encode()
    request = urllib.request.Request(
        JLCPCB_SEARCH_URL, data=payload, headers=JLCPCB_HEADERS
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        envelope = json.load(response)
    if envelope.get("code") != 200:
        raise ValueError(
            f"catalog returned {envelope.get('code')}: {envelope.get('message', '')}"
        )
    parts = envelope["data"]["componentPageInfo"]["list"]
    return next((part for part in parts if part.get("componentCode") == code), None)


def pcb_components(board_path):
    """Return reference and BOM properties from top-level PCB footprints."""
    components = {}
    for _, _, block in top_level_blocks(board_path.read_text(), "footprint"):
        reference = re.search(r'\(property "Reference" "([^"]+)"', block)
        footprint = re.match(r'\(footprint "([^"]+)"', block)
        if not reference or not footprint:
            continue
        properties = dict(re.findall(r'\(property "([^"]+)" "([^"]*)"', block))
        components[reference.group(1)] = {
            "footprint": footprint.group(1),
            "properties": properties,
        }
    return components


DATASHEET_COVERAGE = {
    "100ZLJ100M12.5X16": "C1_100ZLJ100M12.5X16",
    "2.54-2*3PPin": "J5_C65114",
    "2.54-1x6PStraight pin": "J6_C37208",
    "25TRV220M8X10.5": "C9_25TRV220M8X10.5",
    "0603WAF1000T5E": "R3-R21_UNI-ROYAL_0805W8F",
    "0603WAF1001T5E": "R3-R21_UNI-ROYAL_0805W8F",
    "0603WAF1002T5E": "R3-R21_UNI-ROYAL_0805W8F",
    "0603WAF1003T5E": "R3-R21_UNI-ROYAL_0805W8F",
    "0603WAF1433T5E": "R3-R21_UNI-ROYAL_0805W8F",
    "0603WAF4701T5E": "R3-R21_UNI-ROYAL_0805W8F",
    "0603WAF4702T5E": "R3-R21_UNI-ROYAL_0805W8F",
    "0603WAF6800T5E": "R3-R21_UNI-ROYAL_0805W8F",
    "0805W8F1004T5E": "R3-R21_UNI-ROYAL_0805W8F",
    "ABS10A-13": "BR1_ABS10A-13",
    "AO3400A": "Q1_AO3400A",
    "ARG05FTC4122": "R12_ARG05FTC4122",
    "CC0603JRNPO9BN560": "C6_CC0805JRNPO9BN560",
    "CC0603KRX7R7BB105": "C10_C11_C15_C16_Yageo_CC0603_X7R",
    "CC0603KRX7R9BB104": "C10_C11_C15_C16_Yageo_CC0603_X7R",
    "CC0603KRX7R9BB474": "C10_C11_C15_C16_Yageo_CC0603_X7R",
    "CDSOD323-T03SC": "D4_D5_CDSOD323-T03SC",
    "CL10C222JB8NNNC": "C4_C5_CL10C222JB8NNNC",
    "CL31B106KAHNNNE": "C12_C13_CL31B106KAHNNNE",
    "CL32B226KAJNNNE": "C7_C8_C14_CL32B226KAJNNNE",
    "DB125-3.5-2P-GN-S": "J1_DB125-3.5-2P-GN-S",
    "DB125-3.5-3P-GN-S": "J2_DB125-3.5-3P-GN-S",
    "DB125-3.5-4P-GN-S": "J3_DB125-3.5-4P-GN-S",
    "ESP32-C3-WROOM-02-N4": "U2_ESP32-C3-WROOM-02-N4",
    "G5V-1 DC5": "K1_G5V-1-DC5",
    "GRM32ER72A225KA35L": "C2_C3_GRM32ER72A225KA35L",
    "LM5164DDAR": "U1_LM5164",
    "LTST-C171KGKT": "D7_LTST-C171KGKT",
    "LTST-C171KSKT": "D3_LTST-C171KSKT",
    "LTST-C171TBKT": "D6_LTST-C171TBKT",
    "RC0603FR-07453KL": "R1-R21_Yageo_RC0805",
    "RC0805FR-07210KL": "R1-R21_Yageo_RC0805",
    "RT0805BRD07187KL": "R14_RT0805BRD07187KL",
    "SMCJ48A": "D1_SMCJ48A",
    "SRN6045TA-470M": "L1_SRN6045TA-470M",
    "SS14": "D2_SS14_MDD",
    "SST0500": "F1_SST0500",
    "TLV75733PDYDR": "U3_TLV75733",
    "TS-1088-AR02016": "SW1_SW2_TS-1088-AR02016",
}

# These reviewed family documents encode the exact variants through their
# ordering systems or dimensional tables instead of printing every MPN verbatim.
REVIEWED_SERIES_COVERAGE = {
    ("C2_C3_GRM32ER72A225KA35L", "GRM32ER72A225KA35L"),
    ("C6_CC0805JRNPO9BN560", "CC0603JRNPO9BN560"),
    ("C9_25TRV220M8X10.5", "25TRV220M8X10.5"),
    ("K1_G5V-1-DC5", "G5V-1 DC5"),
    ("R1-R21_Yageo_RC0805", "RC0603FR-07453KL"),
    ("R1-R21_Yageo_RC0805", "RC0805FR-07210KL"),
    ("R12_ARG05FTC4122", "ARG05FTC4122"),
    ("R14_RT0805BRD07187KL", "RT0805BRD07187KL"),
    ("R3-R21_UNI-ROYAL_0805W8F", "0603WAF1000T5E"),
    ("R3-R21_UNI-ROYAL_0805W8F", "0603WAF1001T5E"),
    ("R3-R21_UNI-ROYAL_0805W8F", "0603WAF1002T5E"),
    ("R3-R21_UNI-ROYAL_0805W8F", "0603WAF1003T5E"),
    ("R3-R21_UNI-ROYAL_0805W8F", "0603WAF1433T5E"),
    ("R3-R21_UNI-ROYAL_0805W8F", "0603WAF4701T5E"),
    ("R3-R21_UNI-ROYAL_0805W8F", "0603WAF4702T5E"),
    ("R3-R21_UNI-ROYAL_0805W8F", "0603WAF6800T5E"),
    ("R3-R21_UNI-ROYAL_0805W8F", "0805W8F1004T5E"),
}


def validate_local_datasheets(datasheet_path, components):
    """Validate document pairs and exact BOM-to-document coverage."""
    errors = []
    pdfs = {path.stem: path for path in datasheet_path.glob("*.pdf")}
    markdown = {
        path.stem: path
        for path in datasheet_path.glob("*.md")
        if path.name != "README.md"
    }
    for stem in sorted(pdfs.keys() - markdown.keys()):
        errors.append(f"Datasheet {stem}.pdf has no Markdown companion")
    for stem in sorted(markdown.keys() - pdfs.keys()):
        errors.append(f"Datasheet {stem}.md has no PDF companion")
    for path in pdfs.values():
        with path.open("rb") as pdf:
            signature = pdf.read(5)
        if signature != b"%PDF-":
            errors.append(f"Datasheet {path.name} is not a nonempty PDF")
    for path in markdown.values():
        if path.stat().st_size == 0:
            errors.append(f"Datasheet {path.name} is empty")

    readme = (datasheet_path / "README.md").read_text()
    readme_rows = [line for line in readme.splitlines() if line.startswith("|")]
    for path in sorted(pdfs.values()):
        if path.name not in readme:
            errors.append(f"Datasheet README does not link {path.name}")

    used_mpns = set()
    for ref, component in sorted(components.items()):
        fields = component["fields"]
        mpn = fields.get("MPN", "")
        if fields.get("Assembly", "").casefold() == "pcb feature" or not mpn:
            continue
        used_mpns.add(mpn)
        stem = DATASHEET_COVERAGE.get(mpn)
        if not stem:
            errors.append(f"Datasheet manifest does not cover {ref} MPN {mpn}")
            continue
        if stem not in pdfs or stem not in markdown:
            errors.append(f"Datasheet manifest maps {ref} MPN {mpn} to missing {stem}")
            continue
        if not any(
            mpn in row and f"{stem}.pdf" in row and f"{stem}.md" in row
            for row in readme_rows
        ):
            errors.append(
                f"Datasheet README does not map {ref} MPN {mpn} to {stem}"
            )
        markdown_text = markdown[stem].read_text()
        if mpn not in markdown_text and (stem, mpn) not in REVIEWED_SERIES_COVERAGE:
            errors.append(
                f"Datasheet {stem}.md does not name {ref} MPN {mpn} and has no "
                "reviewed series-coverage declaration"
            )

    for mpn in sorted(DATASHEET_COVERAGE.keys() - used_mpns):
        errors.append(f"Datasheet manifest contains unused MPN {mpn}")
    return errors, len(pdfs)


def check_sourcing(schematic_path, board_path, datasheet_path, min_stock):
    """Validate live sourcing plus schematic, PCB, and datasheet metadata."""
    schematic_components = kicad_components(export_kicad_netlist(schematic_path))
    board_components = pcb_components(board_path)
    errors = []

    for ref, schematic in sorted(schematic_components.items()):
        board = board_components.get(ref)
        if not board:
            errors.append(f"PCB is missing schematic reference {ref}")
            continue
        if board["footprint"] != schematic["footprint"]:
            errors.append(
                f"{ref} footprint: schematic={schematic['footprint']!r}, "
                f"PCB={board['footprint']!r}"
            )
        expected_properties = {
            "Value": PCB_VALUE_OVERRIDES.get(ref, schematic["value"]),
            "Datasheet": schematic["datasheet"],
            **{
                field: schematic["fields"].get(field, "")
                for field in CHECKED_FIELDS
            },
        }
        for field, expected in expected_properties.items():
            actual = board["properties"].get(field, "")
            if actual != expected:
                errors.append(
                    f"{ref} PCB {field}: schematic={expected!r}, PCB={actual!r}"
                )

    purchased_parts = {}
    for ref, component in sorted(schematic_components.items()):
        fields = component["fields"]
        assembly = fields.get("Assembly", "")
        if assembly == "PCB FEATURE":
            continue
        code = fields.get("LCSC", "")
        if not re.fullmatch(r"C\d+", code):
            errors.append(f"{ref} has no valid LCSC code: {code!r}")
            continue
        key = (code, fields.get("MPN", ""), fields.get("Manufacturer", ""))
        entry = purchased_parts.setdefault(
            key, {"refs": [], "footprints": set(), "min_stock": 1}
        )
        entry["refs"].append(ref)
        entry["footprints"].add(component["footprint"])
        entry["min_stock"] = min_stock

    catalog_rows = []
    for (code, mpn, manufacturer), expected in sorted(purchased_parts.items()):
        refs = ",".join(expected["refs"])
        try:
            part = query_jlcpcb_part(code)
        except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
            errors.append(f"{code} ({refs}) catalog query failed: {error}")
            continue
        if not part:
            errors.append(f"{code} ({refs}) was not returned by the catalog")
            continue

        actual_mpn = part.get("componentModelEn", "")
        actual_manufacturer = part.get("componentBrandEn", "")
        package = part.get("componentSpecificationEn", "")
        stock = int(part.get("stockCount") or 0)
        if actual_mpn.casefold() != mpn.casefold():
            errors.append(f"{code} MPN: schematic={mpn!r}, catalog={actual_mpn!r}")
        if not manufacturer_matches(manufacturer, actual_manufacturer):
            errors.append(
                f"{code} manufacturer: schematic={manufacturer!r}, "
                f"catalog={actual_manufacturer!r}"
            )
        for footprint in expected["footprints"]:
            if not package_matches(footprint, package):
                errors.append(
                    f"{code} package {package!r} does not match {footprint!r}"
                )
        if not part.get("allowPostFlag") or str(part.get("isBuyComponent")) != "1":
            errors.append(
                f"{code} is not buyable: {part.get('noBuyReason') or 'no reason given'}"
            )
        required_stock = expected["min_stock"]
        if stock < required_stock:
            errors.append(
                f"{code} stock {stock} is below release floor {required_stock}"
            )
        catalog_rows.append((code, refs, actual_mpn, actual_manufacturer, package, stock))

    datasheet_errors, pair_count = validate_local_datasheets(
        datasheet_path, schematic_components
    )
    errors.extend(datasheet_errors)

    if errors:
        print("Sourcing validation failed:\n")
        for error in errors:
            print(f"- {error}")
        return False

    for code, refs, mpn, manufacturer, package, stock in catalog_rows:
        print(
            f"{code:>9}  {stock:>8}  {package:<18}  "
            f"{manufacturer} {mpn} ({refs})"
        )
    print(
        f"Sourcing:     OK, {len(catalog_rows)} unique purchased-part codes; "
        f"part stock >= {min_stock}"
    )
    print(f"PCB metadata: OK, {len(schematic_components)} references matched")
    print(f"Datasheets:   OK, {pair_count} PDF/Markdown pairs")
    return True


def write_connections(output_path=None):
    """Print or write a compact, deterministic view of the circuit contract."""
    lines = [
        f"{name} = {endpoint_list(endpoints)}"
        for name, endpoints in sorted(contract_nets().items())
    ]
    text = "\n".join(lines) + "\n"
    if output_path:
        output_path.write_text(text)
    else:
        print(text, end="")


def main():
    parser = argparse.ArgumentParser(
        description="Check and inspect the textual FieldNode R2 circuit contract."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    check_parser = subparsers.add_parser(
        "check", help="compare the Python contract with the KiCad schematic"
    )
    check_parser.add_argument("--schematic", type=Path, default=SCHEMATIC_PATH)
    sourcing_parser = subparsers.add_parser(
        "sourcing",
        help="validate live LCSC stock, PCB metadata, and local datasheets",
    )
    sourcing_parser.add_argument("--schematic", type=Path, default=SCHEMATIC_PATH)
    sourcing_parser.add_argument(
        "--board", type=Path, default=PROJECT / "fieldnode-r2.kicad_pcb"
    )
    sourcing_parser.add_argument(
        "--datasheets", type=Path, default=PROJECT / "datasheets"
    )
    sourcing_parser.add_argument("--min-stock", type=int, default=100)
    connections_parser = subparsers.add_parser(
        "connections", help="show the deterministic textual connectivity report"
    )
    connections_parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    if args.command == "check":
        raise SystemExit(0 if check_contract(args.schematic) else 1)
    if args.command == "sourcing":
        valid = check_sourcing(
            args.schematic, args.board, args.datasheets, args.min_stock
        )
        raise SystemExit(0 if valid else 1)
    write_connections(args.output)


SCHEMATIC_POSITIONS = {
    "J1": (25.40, 35.56), "F1": (58.42, 35.56), "BR1": (78.74, 43.18),
    "D1": (40.64, 60.96), "C1": (63.50, 71.12), "C2": (88.90, 60.96),
    "C3": (109.22, 73.66), "U1": (132.08, 43.18), "C4": (152.40, 27.94),
    "L1": (167.64, 40.64), "R15": (154.94, 55.88), "C5": (175.26, 55.88),
    "C6": (175.26, 68.58), "R1": (193.04, 68.58), "R2": (193.04, 81.28),
    "C7": (213.36, 81.28), "C8": (238.76, 81.28), "C9": (264.16, 81.28),
    "R12": (106.68, 55.88), "R13": (96.52, 33.02), "R14": (96.52, 48.26),
    "R11": (124.46, 71.12), "TP4": (144.78, 71.12),
    "#FLG01": (88.90, 45.72), "#FLG02": (116.84, 81.28), "#FLG03": (182.88, 58.42),
    "U3": (127.00, 104.14), "C12": (109.22, 111.76), "C13": (144.78, 111.76),
    "U2": (175.26, 129.54), "C14": (157.48, 157.48), "C15": (170.18, 157.48),
    "R16": (134.62, 137.16), "C16": (147.32, 147.32), "SW1": (129.54, 147.32),
    "R17": (200.66, 147.32), "SW2": (215.90, 147.32), "R19": (139.70, 121.92),
    "R10": (129.54, 175.26), "D6": (111.76, 175.26),
    "R18": (152.40, 175.26), "D7": (170.18, 175.26),
    "J5": (238.76, 111.76), "J6": (264.16, 129.54),
    "K1": (233.68, 30.48), "Q1": (203.20, 35.56), "R3": (182.88, 35.56),
    "R4": (203.20, 55.88), "D2": (218.44, 53.34), "R5": (226.06, 66.04),
    "D3": (243.84, 66.04), "J2": (266.70, 30.48),
    "J3": (25.40, 106.68), "D4": (50.80, 106.68), "R6": (76.20, 106.68),
    "R7": (101.60, 96.52), "C10": (101.60, 116.84), "TP7": (119.38, 106.68),
    "D5": (50.80, 139.70),
    "R8": (76.20, 147.32), "R9": (101.60, 137.16), "C11": (101.60, 157.48),
    "TP8": (119.38, 147.32), "TP1": (25.40, 182.88), "TP2": (43.18, 182.88),
    "TP3": (60.96, 182.88), "TP5": (78.74, 182.88),
}


def top_level_blocks(text, kind):
    """Return spans for top-level KiCad S-expression blocks of one kind."""
    blocks = []
    for match in re.finditer(rf"\n[ \t]+(\({kind}(?=\s))", text):
        start = match.start(1)
        depth = 0
        quoted = False
        escaped = False
        for end in range(start, len(text)):
            char = text[end]
            if escaped:
                escaped = False
            elif char == "\\" and quoted:
                escaped = True
            elif char == '"':
                quoted = not quoted
            elif not quoted:
                if char == "(":
                    depth += 1
                elif char == ")":
                    depth -= 1
                    if depth == 0:
                        blocks.append((start, end + 1, text[start : end + 1]))
                        break
    return blocks


def position(block):
    match = re.search(r"\(at (-?[\d.]+) (-?[\d.]+)", block)
    if not match:
        raise ValueError("Schematic item has no position")
    return float(match.group(1)), float(match.group(2))


def shift(block, dx, dy):
    def move(match):
        return f"{match.group(1)}{float(match.group(2)) + dx:.3f} {float(match.group(3)) + dy:.3f}"

    return re.sub(r"(\(at )(-?[\d.]+) (-?[\d.]+)", move, block)


def shift_points(block, dx, dy):
    def move(match):
        return f"{match.group(1)}{float(match.group(2)) + dx:.3f} {float(match.group(3)) + dy:.3f}"

    return re.sub(r"(\(xy )(-?[\d.]+) (-?[\d.]+)", move, block)


def upright_values(block):
    return re.sub(
        r'(\(property "Value" "[^"]+"\s+\(at -?[\d.]+ -?[\d.]+) 180(?:\.0)?\)',
        r"\1 0)",
        block,
    )


def heading(text, x, y):
    item_uuid = uuid.uuid5(uuid.NAMESPACE_URL, f"fieldnode-r2-heading:{text}")
    return f'''  (text "{text}"
    (exclude_from_sim no)
    (at {x} {y} 0)
    (effects
      (font (size 1.8 1.8) (thickness 0.3))
      (justify left bottom))
    (uuid "{item_uuid}"))
'''


def no_connect(x, y, key):
    item_uuid = uuid.uuid5(uuid.NAMESPACE_URL, f"fieldnode-r2-no-connect:{key}")
    return f'''  (no_connect
    (at {x:.3f} {y:.3f})
    (uuid "{item_uuid}"))
'''


def wire_segments(points):
    """Build a simple orthogonal wiring tree between schematic pin anchors."""
    points = sorted(set(points))
    if len(points) < 2:
        return []

    xs = [point[0] for point in points]
    ys = [point[1] for point in points]
    segments = []
    if max(xs) - min(xs) >= max(ys) - min(ys):
        trunk = sorted(ys)[len(ys) // 2]
        segments.append(((min(xs), trunk), (max(xs), trunk)))
        segments.extend(
            (point, (point[0], trunk)) for point in points if point[1] != trunk
        )
    else:
        trunk = sorted(xs)[len(xs) // 2]
        segments.append(((trunk, min(ys)), (trunk, max(ys))))
        segments.extend(
            (point, (trunk, point[1])) for point in points if point[0] != trunk
        )
    return [segment for segment in segments if segment[0] != segment[1]]


def replace_local_labels_with_wires(text):
    """Use wires inside blocks and reserve labels for connections between blocks."""
    labels = []
    for start, end, block in top_level_blocks(text, "global_label"):
        name_match = re.match(r'\(global_label "([^"]+)"', block)
        if name_match:
            labels.append(
                {
                    "start": start,
                    "end": end,
                    "name": name_match.group(1),
                    "point": position(block),
                }
            )

    local_nets = {
        "INPUT_LEG_1",
        "INPUT_LEG_2",
        "AC_FUSED",
        "RON",
        "BOOT",
        "SW",
        "FB",
        "UVLO",
        "PGOOD",
        "RIPPLE_RAMP",
        "GATE",
        "REED_EXT",
        "BTN_EXT",
        "RELAY_NC",
        "RELAY_COM",
        "RELAY_NO",
        "RELAY_LED",
        "STATUS_LED",
        "POWER_LED",
    }
    groups = []
    for name in sorted(local_nets):
        group = [label for label in labels if label["name"] == name]
        if len(group) > 1:
            groups.append((group, set()))

    # These nets cross a block boundary. Keep one label as the interface and
    # wire all other pins in that block to it.
    crossing_groups = (
        ("REED", lambda point: point[0] < 130.0, lambda group: max(group, key=lambda item: item["point"][0])),
        ("BUTTON", lambda point: point[0] < 130.0, lambda group: max(group, key=lambda item: item["point"][0])),
        ("COIL_LOW_1", lambda point: point[0] > 190.0, lambda group: min(group, key=lambda item: item["point"][0])),
    )
    for name, predicate, choose_kept_label in crossing_groups:
        group = [
            label
            for label in labels
            if label["name"] == name and predicate(label["point"])
        ]
        if len(group) > 1:
            groups.append((group, {choose_kept_label(group)["start"]}))

    removals = []
    wires = []
    junctions = []
    for group, kept_starts in groups:
        removals.extend(
            (label["start"], label["end"])
            for label in group
            if label["start"] not in kept_starts
        )
        points = [label["point"] for label in group]
        segments = wire_segments(points)
        for segment_index, (start, end) in enumerate(segments):
            wire_uuid = uuid.uuid5(
                uuid.NAMESPACE_URL,
                f"fieldnode-r2-wire:{group[0]['name']}:{segment_index}:{start}:{end}",
            )
            wires.append(
                f'''  (wire
    (pts
      (xy {start[0]:.3f} {start[1]:.3f}) (xy {end[0]:.3f} {end[1]:.3f})
    )
    (stroke (width 0) (type default))
    (uuid "{wire_uuid}"))
'''
            )

        # KiCad requires an explicit junction where a branch or pin lands on
        # the middle of a trunk segment.
        candidates = set(points)
        candidates.update(point for segment in segments for point in segment)
        for point in sorted(candidates):
            on_segments = [
                segment
                for segment in segments
                if min(segment[0][0], segment[1][0]) <= point[0] <= max(segment[0][0], segment[1][0])
                and min(segment[0][1], segment[1][1]) <= point[1] <= max(segment[0][1], segment[1][1])
            ]
            if len(on_segments) < 2 and not any(
                point != segment[0] and point != segment[1] for segment in on_segments
            ):
                continue
            junction_uuid = uuid.uuid5(
                uuid.NAMESPACE_URL, f"fieldnode-r2-junction:{group[0]['name']}:{point}"
            )
            junctions.append(
                f'''  (junction
    (at {point[0]:.3f} {point[1]:.3f})
    (diameter 0)
    (color 0 0 0 0)
    (uuid "{junction_uuid}"))
'''
            )

    for start, end in sorted(removals, reverse=True):
        text = text[:start] + text[end:]
    closing = text.rfind(")")
    return text[:closing] + "".join(wires + junctions) + text[closing:]


def arrange_schematic(source, destination):
    """Arrange generated symbols into readable functional blocks."""
    text = source.read_text()
    symbol_blocks = top_level_blocks(text, "symbol")
    symbols = {}
    for block in symbol_blocks:
        if "(lib_id " not in block[2]:
            continue
        match = re.search(r'\(property "Reference" "([^"]+)"', block[2])
        if match:
            symbols[match.group(1)] = block

    missing = SCHEMATIC_POSITIONS.keys() - symbols.keys()
    if missing:
        raise ValueError(f"Missing generated symbols: {', '.join(sorted(missing))}")

    old_positions = {ref: position(block[2]) for ref, block in symbols.items()}
    shifts = {
        ref: (target[0] - old_positions[ref][0], target[1] - old_positions[ref][1])
        for ref, target in SCHEMATIC_POSITIONS.items()
    }

    # Power symbols are generated at module and regulator pins. Anchor them to
    # those pins instead of whichever component center happens to be nearest.
    attached_symbol_offsets = (
        ("U1", "power:GND", (-2.54, 12.70)),
        ("U1", "power:GND", (2.54, 12.70)),
    )
    for ref, block in symbols.items():
        lib_id_match = re.search(r'\(lib_id "([^"]+)"', block[2])
        if not lib_id_match:
            continue
        original_position = old_positions[ref]
        for anchor_ref, lib_id, offset in attached_symbol_offsets:
            expected_position = (
                old_positions[anchor_ref][0] + offset[0],
                old_positions[anchor_ref][1] + offset[1],
            )
            if lib_id_match.group(1) == lib_id and math.dist(original_position, expected_position) < 0.01:
                target_position = (
                    SCHEMATIC_POSITIONS[anchor_ref][0] + offset[0],
                    SCHEMATIC_POSITIONS[anchor_ref][1] + offset[1],
                )
                shifts[ref] = (
                    target_position[0] - original_position[0],
                    target_position[1] - original_position[1],
                )
                break

    replacements = []
    for ref, block in symbols.items():
        if ref in shifts:
            item_shift = shifts[ref]
        else:
            nearest_ref = min(
                SCHEMATIC_POSITIONS,
                key=lambda target_ref: math.dist(old_positions[ref], old_positions[target_ref]),
            )
            item_shift = shifts[nearest_ref]
        replacements.append((block[0], block[1], upright_values(shift(block[2], *item_shift))))

    direct_label_offsets = {
        ("U1", "HV"): (-12.70, -7.62),
        ("U1", "UVLO"): (-12.70, -2.54),
        ("U1", "RON"): (-12.70, 5.08),
        ("U1", "BOOT"): (12.70, -7.62),
        ("U1", "SW"): (12.70, -2.54),
        ("U1", "FB"): (12.70, 2.54),
        ("U1", "PGOOD"): (12.70, 5.08),
        ("U2", "ESP_EN"): (-15.24, 17.78),
        ("U2", "SPARE_GPIO2"): (-15.24, 7.62),
        ("U2", "SPARE_GPIO3"): (-15.24, 5.08),
        ("U2", "RELAY_GPIO"): (-15.24, 2.54),
        ("U2", "REED"): (-15.24, 0.00),
        ("U2", "BUTTON"): (-15.24, -2.54),
        ("U2", "STATUS"): (-15.24, -5.08),
        ("U2", "SPARE_GPIO8"): (-15.24, -7.62),
        ("U2", "ESP_BOOT"): (-15.24, -10.16),
        ("U2", "SPARE_GPIO10"): (-15.24, -12.70),
        ("U2", "SPARE_GPIO18"): (-15.24, -15.24),
        ("U2", "SPARE_GPIO19"): (-15.24, -17.78),
        ("U2", "RX"): (15.24, 17.78),
        ("U2", "TX"): (15.24, 15.24),
    }
    for block in top_level_blocks(text, "global_label"):
        label_position = position(block[2])
        label_match = re.match(r'\(global_label "([^"]+)"', block[2])
        direct_target = None
        for (anchor_ref, label), offset in direct_label_offsets.items():
            original_pin_position = (
                old_positions[anchor_ref][0] + offset[0],
                old_positions[anchor_ref][1] + offset[1],
            )
            if label_match and label_match.group(1) == label and math.dist(label_position, original_pin_position) < 0.01:
                direct_target = (
                    SCHEMATIC_POSITIONS[anchor_ref][0] + offset[0],
                    SCHEMATIC_POSITIONS[anchor_ref][1] + offset[1],
                )
                break
        if direct_target:
            label_shift = (
                direct_target[0] - label_position[0],
                direct_target[1] - label_position[1],
            )
        else:
            nearest_ref = min(
                SCHEMATIC_POSITIONS,
                key=lambda ref: math.dist(label_position, old_positions[ref]),
            )
            label_shift = shifts[nearest_ref]
        replacements.append((block[0], block[1], shift(block[2], *label_shift)))

    # Shift each short generated wire stub with the nearest component pin.
    for block in top_level_blocks(text, "wire"):
        point_match = re.search(r"\(xy (-?[\d.]+) (-?[\d.]+)", block[2])
        if not point_match:
            continue
        wire_position = float(point_match.group(1)), float(point_match.group(2))
        nearest_ref = min(
            SCHEMATIC_POSITIONS,
            key=lambda ref: math.dist(wire_position, old_positions[ref]),
        )
        replacements.append((block[0], block[1], shift_points(block[2], *shifts[nearest_ref])))

    for block in top_level_blocks(text, "junction"):
        junction_position = position(block[2])
        nearest_ref = min(
            SCHEMATIC_POSITIONS,
            key=lambda ref: math.dist(junction_position, old_positions[ref]),
        )
        replacements.append((block[0], block[1], shift(block[2], *shifts[nearest_ref])))

    for start, end, replacement in sorted(replacements, reverse=True):
        text = text[:start] + replacement + text[end:]

    text = text.replace('(paper "A3")', '(paper "A4")', 1)
    section_headings = "".join(
        (
            heading("20-30VAC / 20-40VDC INPUT AND FIXED 5V BUCK", 20, 20),
            heading("PROTECTED DRY-CONTACT INPUTS", 20, 88),
            heading("ESP32-C3 CONTROLLER, DEBUG, AND TEST POINTS", 112, 88),
            heading("MOSFET RELAY DRIVER AND DRY CONTACTS", 180, 20),
        )
    )
    program_header_position = SCHEMATIC_POSITIONS["J5"]
    intentional_no_connects = no_connect(
        program_header_position[0] + 7.62,
        program_header_position[1] - 2.54,
        "J5-pin-2",
    )
    closing = text.rfind(")")
    output = text[:closing] + section_headings + intentional_no_connects + text[closing:]
    destination.write_text("\n".join(line.rstrip() for line in output.splitlines()) + "\n")


if __name__ == "__main__":
    main()
