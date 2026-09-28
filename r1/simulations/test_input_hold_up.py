"""Unit and real-ngspice checks for the input-energy model."""

import csv
from dataclasses import replace
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

from input_hold_up import (
    CORNERS, Case, UVLO_FALL, UVLO_RISE, cases, deck, parse_measurements, simulate,
)


class InputModelTests(unittest.TestCase):
    def test_uvlo_uses_falling_threshold_and_resistor_tolerances(self):
        self.assertAlmostEqual(UVLO_FALL, 9.2253254324)
        self.assertAlmostEqual(UVLO_RISE, 9.9300377918)
        self.assertGreater(UVLO_FALL, 1.4 * (1 + 1e6 / 187e3))
        self.assertLess(UVLO_FALL, UVLO_RISE)

    def test_phase_is_rectified_period(self):
        self.assertAlmostEqual(Case(hz=50, phase=.5).cut_time, .205)
        self.assertAlmostEqual(Case(hz=60, phase=.5).cut_time, .2041666667)
        self.assertEqual(Case(hz=0, phase=.5).cut_time, .2)

    def test_deck_keeps_correct_input_energy(self):
        netlist = deck(Case())
        self.assertIn(".param pin=3.125", netlist)
        self.assertIn("C1 bulk 0 80u", netlist)
        self.assertIn("C23 vin_rect 0 2.2u", netlist)
        self.assertIn("RSOURCE bridge_source rect 3", netlist)
        self.assertNotIn("LM5164_FUNC", netlist)
        self.assertNotIn("crossing WHEN", netlist)
        self.assertIn("uic", netlist)

    def test_sweep_includes_all_loads_and_dips(self):
        planned = cases(16)
        self.assertEqual(len([c for c in planned if c.kind == "baseline"]), 108)
        self.assertEqual({c.cap_uf for c in planned}, {100, 220, 470})
        self.assertEqual({c.remaining for c in planned}, {0, .5, .8, 1})
        self.assertTrue(all(c.phase == 0 for c in planned if c.hz == 0))
        self.assertEqual(len(planned), len(set(planned)))
        self.assertEqual(len(cases(64)), 2946)

    def test_failed_analysis_is_not_a_pass(self):
        for text in ("", "doAnalyses: TRAN: Timestep too small", "run simulation(s) aborted"):
            with self.assertRaises(RuntimeError):
                parse_measurements(text)
        incomplete = "before_min = 20\nbefore_max = 28\nafter_min = 16\nat_cut = 20\n"
        with self.assertRaises(RuntimeError):
            parse_measurements(incomplete)

    def test_missing_crossing_is_distinct_from_no_dropout(self):
        valid = "before_min = 20\nbefore_max = 28\nafter_min = 16\nat_cut = 20\ncap_rms = .2\n"
        self.assertNotIn("no_crossing_below_threshold", parse_measurements(valid))
        below = valid.replace("after_min = 16", "after_min = 8")
        self.assertTrue(parse_measurements(below)["no_crossing_below_threshold"])


@unittest.skipUnless(shutil.which("ngspice"), "ngspice required for numerical integration tests")
class NgspiceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)

    def run_case(self, case, name="case", trace=False):
        return simulate(case, self.directory / name, trace=trace)

    def test_ac_matches_independent_thermal_integrator_reference(self):
        corner = replace(CORNERS[1], esr_ohm=1e-6, ceramic_uf=1e-6)
        result = self.run_case(Case(load_a=2.6 * .8 / 5, corner=corner))
        # Verified independently in simulations/thermal.md for 20 VAC, 80 uF, 2.6 W.
        self.assertAlmostEqual(result["before_min"], 15.0768, delta=.02)
        self.assertAlmostEqual(result["cap_rms"], .201731, delta=.001)
        self.assertTrue(result["baseline_ok"])

    def test_hold_time_matches_closed_form_capacitor_discharge(self):
        corner = replace(CORNERS[1], source_ohm=.001, esr_ohm=1e-6, ceramic_uf=1e-6)
        case = Case(kind="hold", hz=0, corner=corner, duration_ms=100, remaining=0)
        result = self.run_case(case)
        capacitance = case.cap_uf * corner.cap_factor * 1e-6
        power = 5 * case.load_a / corner.efficiency
        resistance = 1e6 + 187e3
        expected_ms = 1000 * capacitance * resistance / 2 * math.log(
            (power + result["at_cut"] ** 2 / resistance) /
            (power + UVLO_FALL ** 2 / resistance))
        self.assertAlmostEqual(result["hold_ms"], expected_ms, delta=.01)
        self.assertFalse(result["survived"])

    def test_larger_capacitor_increases_reserve(self):
        small = self.run_case(Case(kind="hold", duration_ms=100, remaining=0), "small")
        large = self.run_case(Case(kind="hold", cap_uf=220, duration_ms=100, remaining=0), "large")
        self.assertGreater(large["before_min"], small["before_min"])
        self.assertGreater(large["hold_ms"], small["hold_ms"])

    def test_short_dc_outage_and_long_dc_outage(self):
        short = self.run_case(Case(kind="outage", hz=0, duration_ms=1, remaining=0), "short")
        long = self.run_case(Case(kind="outage", hz=0, duration_ms=20, remaining=0), "long")
        self.assertTrue(short["survived"])
        self.assertIsNone(short["hold_ms"])
        self.assertFalse(long["survived"])
        self.assertIsNotNone(long["hold_ms"])

    def test_two_ms_ac_outage_depends_on_phase(self):
        case = Case(kind="outage", hz=60, duration_ms=2, remaining=0)
        zero_crossing = self.run_case(case, "zero-crossing")
        trough = self.run_case(replace(case, phase=7/32), "trough")
        self.assertTrue(zero_crossing["survived"])
        self.assertTrue(trough["baseline_ok"])
        self.assertFalse(trough["survived"])
        self.assertLess(trough["hold_ms"], 2)

    def test_time_step_convergence(self):
        base = Case(kind="hold", phase=3/16, duration_ms=100, remaining=0)
        coarse = self.run_case(base, "coarse")
        fine = self.run_case(replace(base, step_us=5), "fine")
        self.assertAlmostEqual(coarse["hold_ms"], fine["hold_ms"], delta=.01)
        self.assertAlmostEqual(coarse["before_min"], fine["before_min"], delta=.02)

    def test_cli_exports_reports_and_resolvable_circuits(self):
        output = self.directory / "report with spaces"
        completed = subprocess.run(
            [sys.executable, str(Path(__file__).with_name("input_hold_up.py")),
             "--phases", "4", "--output", str(output)],
            capture_output=True, text=True, timeout=120)
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        results = json.loads((output / "results.json").read_text())
        self.assertEqual(results["phases"], 4)
        self.assertEqual(len(results["cases"]), len(cases(4)))
        with (output / "cases.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), len(results["cases"]))
        for csv_row, row in zip(rows, results["cases"]):
            self.assertEqual(csv_row["circuit"], row["circuit"])
            self.assertFalse(Path(row["circuit"]).is_absolute())
            self.assertTrue((output / row["circuit"]).is_file())
        self.assertIn("## Short outages", (output / "report.md").read_text())
        plot = ET.parse(output / "hold-up.svg")
        self.assertEqual(len(plot.findall(".//{http://www.w3.org/2000/svg}polyline")), 3)
        for cap in (100, 220, 470):
            self.assertTrue((output / f"trace-{cap}uF/trace.tsv").is_file())

    def test_trace_and_measurement_paths_agree(self):
        case = Case(kind="hold", duration_ms=100, remaining=0)
        plain = self.run_case(case, "plain")
        trace = self.run_case(case, "trace", trace=True)
        self.assertAlmostEqual(plain["hold_ms"], trace["hold_ms"], delta=.005)
        lines = (self.directory / "trace/trace.tsv").read_text().splitlines()
        self.assertIn("vin_rect", lines[0])
        self.assertEqual(len(lines[1].split()), 3)
        self.assertGreater(len(lines), 100)


if __name__ == "__main__":
    unittest.main()
