from pathlib import Path

import kicad_sch_api as ksa

OUT = Path(__file__).with_name("fieldnode-r2-power-sim.kicad_sch")
sch = ksa.create_schematic("fieldnode-r2-power-sim")
sch.set_paper_size("A4")
sch.set_title_block(
    title="FieldNode R2 power startup and load-step simulation",
    rev="1",
    company="FieldNode R2",
    comments={
        1: "System-level ngspice model for KiCad Simulator",
        2: "20 VAC RMS input, 50 Hz; 50 mA to 400 mA to 466 mA load profile",
        3: "Functional regulator model, not for EMI or switch-edge analysis",
    },
)


def add(lib_id, ref, value, pos, rotation=0):
    return sch.components.add(lib_id, ref, value, pos, rotation=rotation)


def net(ref, pin, name):
    sch.add_label(name, pin=(ref, str(pin)), size=0.9)


def nets(ref, mapping):
    for pin, name in mapping.items():
        net(ref, pin, name)


# Input source and bridge rectifier. R16 is an explicit source-impedance assumption.
v1 = add("Simulation_SPICE:VSIN", "V1", "20 VAC RMS / 50 Hz", (30, 70), rotation=180)
v1.add_property("Sim.Device", "V", hidden=True)
v1.add_property("Sim.Type", "SIN", hidden=True)
v1.add_property("Sim.Pins", "1=+ 2=-", hidden=True)
v1.add_property("Sim.Params", "dc=0 ampl=28.284 f=50 td=0 theta=0 phase=0", hidden=True)
nets("V1", {"1": "AC_RAW", "2": "AC_RETURN"})

add("Device:R", "R16", "1", (47, 65), rotation=90)
nets("R16", {"1": "AC_RAW", "2": "AC_LINE"})

for ref, pos, pin_nets in (
    ("D1", (63, 53), {"1": "VIN_RECT", "2": "AC_LINE"}),
    ("D2", (63, 63), {"1": "VIN_RECT", "2": "AC_RETURN"}),
    ("D3", (63, 77), {"1": "AC_LINE", "2": "0"}),
    ("D4", (63, 87), {"1": "AC_RETURN", "2": "0"}),
):
    diode = add("Simulation_SPICE:D", ref, "D", pos)
    diode.add_property("Sim.Device", "D", hidden=True)
    diode.add_property("Sim.Pins", "1=K 2=A", hidden=True)
    diode.add_property("Sim.Params", "is=10n rs=200m n=1.8 bv=600 ibv=5u cjo=10p", hidden=True)
    nets(ref, pin_nets)

# Rectified-input reservoir and ceramic bypass capacitors.
for ref, value, x in (("C1", "100u", 82), ("C2", "2.2u", 92), ("C3", "2.2u", 102)):
    add("Device:C", ref, value, (x, 72), rotation=180)
    nets(ref, {"1": "VIN_RECT", "2": "0"})

# LM5164 and its programming components.
u1 = add("Regulator_Switching:LM5164DDA", "U1", "LM5164_FUNC", (132, 68))
u1.add_property("Sim.Device", "SUBCKT", hidden=True)
u1.add_property("Sim.Library", "LM5164_FUNC.lib", hidden=True)
u1.add_property("Sim.Name", "LM5164_FUNC", hidden=True)
u1.add_property(
    "Sim.Pins",
    "1=GND 2=VIN 3=EN_UVLO 4=RON 5=FB 6=PGOOD 7=BST 8=SW 9=PAD",
    hidden=True,
)
nets(
    "U1",
    {
        "1": "0",
        "2": "VIN_RECT",
        "3": "EN_UVLO",
        "4": "RON",
        "5": "FB",
        "6": "PGOOD",
        "7": "BST",
        "8": "SW",
        "9": "0",
    },
)

add("Device:C", "C4", "2.2n", (153, 51), rotation=90)
nets("C4", {"1": "BST", "2": "SW"})

add("Device:R", "R12", "41.2k", (111, 111), rotation=180)
nets("R12", {"1": "RON", "2": "0"})
add("Device:R", "R13", "1Meg", (108, 57), rotation=180)
nets("R13", {"1": "VIN_RECT", "2": "EN_UVLO"})
add("Device:R", "R14", "187k", (108, 88), rotation=180)
nets("R14", {"1": "EN_UVLO", "2": "0"})

# Inductor DCR is kept explicit so I(L1) remains the plotted inductor current.
add("Device:L", "L1", "47u", (165, 63), rotation=270)
nets("L1", {"1": "LX", "2": "SW"})
add("Device:R", "R17", "200m", (181, 63), rotation=90)
nets("R17", {"1": "LX", "2": "VOUT_5V"})

# Feedback and Type-3 ripple-injection network.
add("Device:R", "R1", "453k", (192, 104), rotation=180)
nets("R1", {"1": "VOUT_5V", "2": "FB"})
add("Device:R", "R2", "143k", (192, 129), rotation=180)
nets("R2", {"1": "FB", "2": "0"})
add("Device:R", "R15", "210k", (158, 105), rotation=180)
nets("R15", {"1": "SW", "2": "RAMP"})
add("Device:C", "C5", "2.2n", (171, 99), rotation=90)
nets("C5", {"1": "RAMP", "2": "VOUT_5V"})
add("Device:C", "C6", "56p", (171, 110), rotation=90)
nets("C6", {"1": "RAMP", "2": "FB"})

# PGOOD open-drain pull-up.
add("Device:R", "R11", "47k", (207, 104), rotation=180)
nets("R11", {"1": "VOUT_5V", "2": "PGOOD"})

# Output ceramic capacitance and electrolytic ESR.
for ref, x in (("C7", 215), ("C8", 225)):
    add("Device:C", ref, "22u", (x, 74), rotation=180)
    nets(ref, {"1": "VOUT_5V", "2": "0"})
add("Device:R", "R18", "150m", (237, 62), rotation=180)
nets("R18", {"1": "VOUT_5V", "2": "C9_TOP"})
add("Device:C", "C9", "220u", (237, 83), rotation=180)
nets("C9", {"1": "C9_TOP", "2": "0"})

# End-user load profile is the sum of three one-shot pulse sources.
for ref, value, delay, x in (
    ("I1", "50m", "5.01m", 248),
    ("I2", "350m", "10.01m", 258),
    ("I3", "66m", "20.01m", 268),
):
    source = add("Simulation_SPICE:IPULSE", ref, value, (x, 69), rotation=180)
    source.add_property("Sim.Device", "I", hidden=True)
    source.add_property("Sim.Type", "PULSE", hidden=True)
    source.add_property("Sim.Pins", "1=+ 2=-", hidden=True)
    source.add_property(
        "Sim.Params",
        f"y1=0 y2={value} td={delay} tr=10u tf=10u tw=100m per=200m",
        hidden=True,
    )
    nets(ref, {"1": "VOUT_5V", "2": "0"})

# Bind the common return to ngspice node 0 and satisfy KiCad's power-pin checks.
add("Simulation_SPICE:0", "#PWR01", "0", (90, 135))
net("#PWR01", "1", "0")
add("power:PWR_FLAG", "#FLG01", "PWR_FLAG", (82, 124))
net("#FLG01", "1", "0")
add("power:PWR_FLAG", "#FLG02", "PWR_FLAG", (98, 124))
net("#FLG02", "1", "VIN_RECT")

sch.add_text("20 VAC INPUT + BRIDGE", (20, 42), size=1.8, bold=True)
sch.add_text("LM5164 5 V BUCK", (113, 42), size=1.8, bold=True)
sch.add_text("OUTPUT + LOAD STEP", (205, 42), size=1.8, bold=True)
sch.add_text(
    "V1 amplitude is 28.284 V peak (20 VAC RMS).\n"
    "Set ampl=42.426 for the 30 VAC maximum-input case.\n"
    "R16=1 ohm is an explicit transformer/wiring assumption.",
    (55, 142),
    size=1.1,
)
sch.add_text(
    "Load profile:\n"
    "0-5 ms: 0 A\n"
    "5.01-10 ms: 50 mA\n"
    "10.01-20 ms: 400 mA ESP32 burst\n"
    "20.01-30 ms: 466 mA burst + two coils/indicators",
    (238, 102),
    size=1.1,
)
sch.add_text(
    "Functional IC model: startup, regulation, approximate ripple, load steps, UVLO, "
    "current limit, and PGOOD.\n"
    "Not valid for EMI, switch-edge ringing, thermal shutdown, quiescent current, "
    "or internal silicon timing.",
    (108, 153),
    size=1.1,
)

sch.save(OUT)
print(OUT)
