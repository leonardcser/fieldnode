"""Generate and validate the FieldNode R2 fabrication and hand-assembly package."""

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import zipfile
from collections import defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
BOARD = PROJECT / "fieldnode-r2.kicad_pcb"
SCHEMATIC = PROJECT / "fieldnode-r2.kicad_sch"
DEFAULT_OUTPUT = PROJECT / "out"
MACOS_KICAD_CLI = Path("/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli")
GERBER_LAYERS = (
    "F.Cu",
    "In1.Cu",
    "In2.Cu",
    "B.Cu",
    "F.Mask",
    "B.Mask",
    "F.Silkscreen",
    "B.Silkscreen",
    "F.Paste",
    "Edge.Cuts",
)
EXPECTED_GERBER_FUNCTIONS = {
    "Copper,L1,Top",
    "Copper,L2,Inr",
    "Copper,L3,Inr",
    "Copper,L4,Bot",
    "Legend,Top",
    "Legend,Bot",
    "SolderMask,Top",
    "SolderMask,Bot",
    "SolderPaste,Top",
    "Profile",
}
PACKAGE_FILES = (
    "fieldnode-r2-gerbers.zip",
    "fieldnode-r2-lcsc-shopping-bom.csv",
    "fieldnode-r2-parts-all.csv",
    "README.md",
    "SHA256SUMS.txt",
)
def kicad_cli() -> Path:
    override = os.environ.get("KICAD_CLI")
    if override:
        executable = Path(override).expanduser()
        if executable.is_file():
            return executable
        raise SystemExit(f"KICAD_CLI does not exist: {executable}")
    if MACOS_KICAD_CLI.is_file():
        return MACOS_KICAD_CLI
    executable = shutil.which("kicad-cli")
    if executable:
        return Path(executable)
    raise SystemExit("kicad-cli was not found. Install KiCad or set KICAD_CLI.")


def run(*args: object) -> None:
    command = [str(arg) for arg in args]
    print("+", " ".join(command), flush=True)
    subprocess.run(command, cwd=PROJECT, check=True)


def natural_key(value: str) -> tuple[object, ...]:
    return tuple(
        int(token) if token.isdigit() else token for token in re.split(r"(\d+)", value)
    )


def split_refs(value: str) -> list[str]:
    return [ref.strip() for ref in value.split(",") if ref.strip()]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def write_csv(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def export_kicad_files(package: Path, temporary: Path) -> Path:
    cli = kicad_cli()
    gerbers = package / "gerbers"
    gerbers.mkdir(parents=True)
    raw_bom = temporary / "bom-all.csv"

    run(
        cli,
        "pcb",
        "export",
        "gerbers",
        "--output",
        gerbers,
        "--layers",
        ",".join(GERBER_LAYERS),
        "--subtract-soldermask",
        "--check-zones",
        BOARD,
    )
    run(
        cli,
        "pcb",
        "export",
        "drill",
        "--output",
        f"{gerbers}/",
        "--format",
        "excellon",
        "--drill-origin",
        "absolute",
        "--excellon-units",
        "mm",
        "--excellon-zeros-format",
        "decimal",
        "--excellon-oval-format",
        "route",
        "--excellon-separate-th",
        "--generate-report",
        "--report-path",
        gerbers / "fieldnode-r2-drill-report.txt",
        BOARD,
    )
    run(
        cli,
        "sch",
        "export",
        "bom",
        "--output",
        raw_bom,
        "--fields",
        "Reference,Value,Footprint,LCSC,Assembly,Manufacturer,MPN,QUANTITY",
        "--labels",
        "Designator,Comment,Footprint,LCSC Part #,Assembly,Manufacturer,MPN,Quantity",
        "--group-by",
        "Value,Footprint,LCSC,Assembly,Manufacturer,MPN",
        "--sort-field",
        "Reference",
        "--exclude-dnp",
        SCHEMATIC,
    )
    return raw_bom


def consolidate_bom(
    rows: list[dict[str, str]], included_assemblies: set[str]
) -> tuple[list[dict[str, str]], list[str]]:
    by_lcsc: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        if row["Assembly"] not in included_assemblies:
            continue
        code = row["LCSC Part #"]
        if not re.fullmatch(r"C\d+", code):
            raise SystemExit(
                f"Missing or invalid JLCPCB/LCSC code for {row['Designator']}: {code!r}"
            )
        by_lcsc[code].append(row)

    consolidated = []
    consolidations = []
    for code, matching_rows in by_lcsc.items():
        identities = {
            (row["Footprint"], row["Manufacturer"], row["MPN"]) for row in matching_rows
        }
        if len(identities) != 1:
            details = "; ".join(
                f"{row['Designator']}={row['Manufacturer']} {row['MPN']} {row['Footprint']}"
                for row in matching_rows
            )
            raise SystemExit(f"Conflicting mappings for {code}: {details}")

        footprint, _manufacturer, mpn = identities.pop()
        refs = sorted(
            {ref for row in matching_rows for ref in split_refs(row["Designator"])},
            key=natural_key,
        )
        comments = {row["Comment"] for row in matching_rows}
        if len(matching_rows) > 1:
            consolidations.append(f"{'/'.join(refs)} use {code}")
        consolidated.append(
            {
                "Comment": comments.pop() if len(comments) == 1 else mpn,
                "Designator": ",".join(refs),
                "Footprint": footprint,
                "LCSC Part #": code,
            }
        )

    return (
        sorted(
            consolidated,
            key=lambda row: natural_key(split_refs(row["Designator"])[0]),
        ),
        consolidations,
    )


def create_boms(package: Path, raw_bom: Path) -> tuple[int, int, list[str]]:
    all_rows = read_csv(raw_bom)
    all_fields = [
        "Designator",
        "Comment",
        "Footprint",
        "LCSC Part #",
        "Assembly",
        "Manufacturer",
        "MPN",
        "Quantity",
    ]
    write_csv(package / "fieldnode-r2-parts-all.csv", all_fields, all_rows)

    shopping_rows, consolidations = consolidate_bom(
        all_rows, {"HAND SMT", "HAND THT", "HAND THT OPTIONAL"}
    )
    for row in shopping_rows:
        row["Quantity"] = str(len(split_refs(row["Designator"])))
    shopping_fields = [
        "Comment",
        "Designator",
        "Footprint",
        "LCSC Part #",
        "Quantity",
    ]
    write_csv(
        package / "fieldnode-r2-lcsc-shopping-bom.csv",
        shopping_fields,
        shopping_rows,
    )
    fitted_refs = {
        ref for row in shopping_rows for ref in split_refs(row["Designator"])
    }
    return len(shopping_rows), len(fitted_refs), consolidations


def create_gerber_zip(package: Path) -> None:
    gerbers = package / "gerbers"
    allowed_suffixes = {
        ".gtl",
        ".g1",
        ".g2",
        ".gbl",
        ".gts",
        ".gbs",
        ".gto",
        ".gbo",
        ".gtp",
        ".gm1",
        ".gbrjob",
        ".drl",
    }
    files = sorted(
        (path for path in gerbers.iterdir() if path.suffix in allowed_suffixes),
        key=lambda path: path.name,
    )
    with zipfile.ZipFile(
        package / "fieldnode-r2-gerbers.zip",
        "w",
        compression=zipfile.ZIP_DEFLATED,
        compresslevel=9,
    ) as archive:
        for path in files:
            archive.write(path, path.name)


def package_readme(part_rows: int, fitted_refs: int, consolidations: list[str]) -> str:
    consolidation_note = ""
    if consolidations:
        consolidation_note = (
            " Identical parts with different schematic labels are intentionally "
            f"consolidated: {', '.join(consolidations)}."
        )
    return f"""# FieldNode R2 fabrication and hand-assembly package

This directory contains fabrication and sourcing outputs generated from the
current `fieldnode-r2.kicad_pcb` and `fieldnode-r2.kicad_sch` files. JLCPCB
fabricates the bare PCB only; all components are installed by hand.

## Files

| File | Use |
|---|---|
| `fieldnode-r2-gerbers.zip` | Upload on the JLCPCB PCB quotation page; includes the top paste layer for the stencil |
| `fieldnode-r2-lcsc-shopping-bom.csv` | Upload to the LCSC BOM tool to buy every fitted and optional part |
| `fieldnode-r2-parts-all.csv` | Design audit containing sourcing and assembly metadata; do not upload it |
| `SHA256SUMS.txt` | Checksums for detecting accidental file changes |
| `gerbers/` | Unpacked Gerber, drill, and drill-report files for local inspection |

The shopping BOM contains {part_rows} unique LCSC lines covering {fitted_refs}
fitted or optional references. TP1-TP8 are omitted because they are bare copper
features fabricated as part of the PCB.{consolidation_note}

## PCB quotation selections

Confirm that JLCPCB's Gerber viewer detects these values before ordering:

- Product type: PCB, single design, no panelization.
- Board size: approximately 85 x 40 mm (Gerber X2 bounds: 85.05 x 40.05 mm).
- Layers: 4.
- Layer order: `F.Cu` / `GND` / `POWER` / `B.Cu`.
- Material: FR-4.
- Finished thickness: 1.6 mm.
- Copper: 1 oz outer layers and 0.5 oz inner layers.
- Surface finish: ENIG.
- Solder mask: black, both sides.
- Silkscreen: white.
- Via covering: tented, matching the PCB settings and `SOW.md`. Preserve the explicit U2 thermal-via mask openings shown in the Gerbers. If JLCPCB substitutes a different via-covering process, confirm that these openings are preserved before approval.
- Impedance control: no controlled-impedance requirement.
- Gold fingers, castellated holes, and edge plating: no.
- Different designs: 1.
- Electrical test: flying-probe test enabled.
- Order number: select `Remove order number`; no location is designated.

Do not proceed if the viewer reports two layers, omits `GND` or `POWER`, changes
the outline, or does not recognize both PTH and NPTH drill files.

## Stencil selections

For manual top-side SMT assembly, order the stencil with the PCB Gerber ZIP,
which includes `fieldnode-r2-F_Paste.gtp`, and select:

- Side: top only.
- Framework: no / frameless.
- Finished size: approximately 140 x 100 mm.
- Valid cutting area: larger than the 85.05 x 40.05 mm PCB; verify the area listed for the selected stencil.
- Thickness: 0.10 mm.
- Step stencil: no.
- Process: laser-cut solder-paste stencil.
- Polishing: electropolishing.
- Fiducials: none.
- Nano-coating: optional.

The PCB Gerber ZIP includes the finalized top paste layer. Use this stencil
remark: `Please make the stencil as per the solder paste layer, and don't modify
the file. Please make the stencil according to the solder paste layer, and
ignore the difference on solder mask layer. Do not add apertures for TP1-TP8,
through-hole pads, mounting holes, or mask-only U2 thermal-via openings.`

The segmented paste-only thermal apertures for U1, U2, and U3 are intentional;
do not merge, resize, or otherwise reinterpret them.

## Hand assembly

- Use `fieldnode-r2-lcsc-shopping-bom.csv` to order the exact listed parts.
- J5 and J6 are optional; omit them unless the development headers are needed.
- Use the top-side stencil for solder paste, place every SMT component on the
  top side, then reflow with a profile suitable for the selected paste.
- Verify the orientation of BR1, D1-D9, C9, U1-U3, and U2's antenna end before
  reflow. Also check F1, L1, Q1-Q2, SW1-SW2, and every asymmetric package.
- Install C1, K1-K2, J1-J4, and optional J5-J6 after SMT reflow.
- C1 pad 1 is `HV` / positive and pad 2 is `GND` / negative. Confirm the
  external `+` marking before soldering.
- TP1-TP8 are bare PCB test pads and require no component.
- Clean and inspect the board, then check for shorts before first power-up.

## Gerber and DFM review

Release requires zero unconnected pads and zero active PCB DRC violations.
The R2 placement/routing handoff is not approved for fabrication. Complete
placement, routing, zone refill, and validation before ordering. The
four PCB-only mounting holes are reviewed schematic-parity exclusions. Do not
approve copper, drill, outline, annular-ring, solder-mask, or missing-layer
warnings without review.

Before production quantity, complete the electrical, programming, Wi-Fi,
thermal, and AC/DC acceptance tests in `SOW.md`.
"""


def create_checksums(package: Path) -> None:
    names = [name for name in PACKAGE_FILES if name != "SHA256SUMS.txt"]
    lines = []
    for name in names:
        digest = hashlib.sha256((package / name).read_bytes()).hexdigest()
        lines.append(f"{digest}  {name}")
    (package / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n")


def validate_package(package: Path) -> tuple[int, int]:
    missing = [name for name in PACKAGE_FILES if not (package / name).is_file()]
    if missing:
        raise SystemExit(f"Missing package files: {', '.join(missing)}")

    shopping_bom = read_csv(package / "fieldnode-r2-lcsc-shopping-bom.csv")
    all_parts = read_csv(package / "fieldnode-r2-parts-all.csv")
    shopping_codes = [row["LCSC Part #"] for row in shopping_bom]
    if len(shopping_codes) != len(set(shopping_codes)):
        raise SystemExit("The LCSC shopping BOM contains repeated LCSC rows")
    if not all(re.fullmatch(r"C\d+", code) for code in shopping_codes):
        raise SystemExit("The LCSC shopping BOM contains an invalid LCSC code")
    shopping_refs = {
        ref for row in shopping_bom for ref in split_refs(row["Designator"])
    }
    expected_shopping_refs = {
        ref
        for row in all_parts
        if row["Assembly"] != "PCB FEATURE"
        for ref in split_refs(row["Designator"])
    }
    if shopping_refs != expected_shopping_refs:
        raise SystemExit(
            "The LCSC shopping BOM does not cover every fitted component: "
            f"missing={sorted(expected_shopping_refs - shopping_refs, key=natural_key)}, "
            f"extra={sorted(shopping_refs - expected_shopping_refs, key=natural_key)}"
        )

    job = json.loads((package / "gerbers" / "fieldnode-r2-job.gbrjob").read_text())
    functions = {entry["FileFunction"] for entry in job.get("FilesAttributes", [])}
    if functions != EXPECTED_GERBER_FUNCTIONS:
        raise SystemExit(f"Unexpected Gerber layer functions: {sorted(functions)}")

    paste = package / "gerbers" / "fieldnode-r2-F_Paste.gtp"
    if "%TF.FileFunction,Paste,Top*%" not in paste.read_text(encoding="utf-8"):
        raise SystemExit("Stencil Gerber is not identified as the top paste layer")

    with zipfile.ZipFile(package / "fieldnode-r2-gerbers.zip") as archive:
        bad_file = archive.testzip()
        if bad_file:
            raise SystemExit(f"Corrupt Gerber ZIP member: {bad_file}")
        names = set(archive.namelist())
        if not {"fieldnode-r2-PTH.drl", "fieldnode-r2-NPTH.drl"} <= names:
            raise SystemExit("Gerber ZIP is missing PTH or NPTH drill data")
        if "fieldnode-r2-F_Paste.gtp" not in names:
            raise SystemExit("Gerber ZIP is missing the top paste layer")

    for line in (package / "SHA256SUMS.txt").read_text().splitlines():
        expected, name = line.split("  ", 1)
        actual = hashlib.sha256((package / name).read_bytes()).hexdigest()
        if actual != expected:
            raise SystemExit(f"Checksum mismatch for {name}")

    print(
        f"Shopping BOM: {len(shopping_bom)} unique LCSC rows, "
        f"{len(shopping_refs)} fitted or optional refs"
    )
    print("Gerbers: four copper layers plus masks, legends, outline, PTH, and NPTH")
    print("Stencil: validated top paste Gerber included in the PCB Gerber ZIP")
    print("Package validation: OK")
    return len(shopping_bom), len(shopping_refs)


def install_package(staging: Path, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    managed = ("gerbers", *PACKAGE_FILES)
    obsolete = ("fieldnode-r2-F_Paste.gtp",)
    for name in (*managed, *obsolete):
        destination = output / name
        if destination.is_dir():
            shutil.rmtree(destination)
        elif destination.exists():
            destination.unlink()
    for name in managed:
        shutil.move(staging / name, output / name)


def generate(output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(
        prefix="fieldnode-r2-manufacturing-"
    ) as temporary_name:
        temporary = Path(temporary_name)
        staging = temporary / "package"
        staging.mkdir()
        raw_bom = export_kicad_files(staging, temporary)
        part_rows, fitted_refs, consolidations = create_boms(staging, raw_bom)
        create_gerber_zip(staging)
        (staging / "README.md").write_text(
            package_readme(part_rows, fitted_refs, consolidations), encoding="utf-8"
        )
        create_checksums(staging)
        validate_package(staging)
        install_package(staging, output)
    print(f"Manufacturing package: {output}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("generate", "validate"))
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"package directory (default: {DEFAULT_OUTPUT})",
    )
    args = parser.parse_args()
    output = args.output.resolve()
    if args.action == "generate":
        generate(output)
    else:
        validate_package(output)


if __name__ == "__main__":
    main()
