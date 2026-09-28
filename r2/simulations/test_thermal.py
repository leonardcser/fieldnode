"""Physics invariants and numerical convergence for the thermal screening model."""

from dataclasses import replace
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from thermal import (
    COOLING, ELECTRICAL, GEOMETRY, INPUTS, power_budget, radiation,
    report, reservoir, run_sweep, temperature_for_heat, thermal_state,
)


class ThermalTests(unittest.TestCase):
    def test_geometry_units(self):
        self.assertAlmostEqual(GEOMETRY.shell_area, .0347)
        self.assertAlmostEqual(GEOMETRY.board_area, .0068)
        self.assertGreater(GEOMETRY.solar_area, .110 * .080)
        self.assertLess(GEOMETRY.solar_area, GEOMETRY.shell_area / 2)

    def test_zero_heat_reaches_ambient(self):
        for ambient in (-20, 25, 40, 60):
            for cooling in COOLING:
                result = thermal_state(0, ambient, cooling)
                for key in ("board_c", "shell_inner_c", "shell_outer_c", "cavity_air_c"):
                    self.assertAlmostEqual(result[key], ambient)

    def test_radiation_sign_and_inverse(self):
        self.assertAlmostEqual(radiation(.01, .9, 40, 40), 0)
        self.assertAlmostEqual(radiation(.01, .9, 40, 20), -radiation(.01, .9, 20, 40))
        temperature = temperature_for_heat(40, 2, .03, .9, .15)
        self.assertAlmostEqual(radiation(.03, .9, temperature, 40) + .15 * (temperature - 40), 2)

    def test_heat_balance_and_temperature_ordering(self):
        for cooling in COOLING:
            for flux, fraction in ((0, 0), (1000, 0), (1000, .5)):
                result = thermal_state(2, 40, cooling, flux, .9, fraction)
                self.assertLess(result["balance_error_w"], 1e-9)
                self.assertGreater(result["board_c"], result["cavity_air_c"])
                self.assertGreater(result["cavity_air_c"], result["shell_inner_c"])
                self.assertGreater(result["shell_inner_c"], result["shell_outer_c"])
                self.assertGreater(result["shell_outer_c"], 40)

    def test_monotonic_heat_ambient_sun_and_cooling(self):
        base = thermal_state(1, 25, COOLING[0])
        for result in (thermal_state(2, 25, COOLING[0]),
                       thermal_state(1, 40, COOLING[0]),
                       thermal_state(1, 25, COOLING[0], 1000, .3),
                       thermal_state(1, 25, COOLING[1])):
            self.assertGreater(result["board_c"], base["board_c"])

    def test_solar_is_not_double_counted(self):
        outside = thermal_state(1, 40, COOLING[0], 1000, .9, 0)
        inside = thermal_state(1, 40, COOLING[0], 1000, .9, .5)
        self.assertEqual(inside["shell_outer_c"], outside["shell_outer_c"])
        self.assertGreater(inside["board_c"], outside["board_c"])
        unpowered = thermal_state(0, 40, COOLING[0], 1000, .9, 0)
        self.assertAlmostEqual(unpowered["board_c"], unpowered["shell_outer_c"])

    def test_thicker_wall_and_blocked_rear_increase_temperature(self):
        base = thermal_state(1, 40, COOLING[0])
        for cooling in (replace(COOLING[0], wall_m=.003),
                        replace(COOLING[0], rear_blocked=True)):
            self.assertGreater(thermal_state(1, 40, cooling)["board_c"], base["board_c"])

    def test_power_budget_does_not_double_count_rails(self):
        for electrical in ELECTRICAL:
            result = power_budget(.345, 2, 20, 50, electrical)
            losses = result["losses_w"]
            expected = (result["converter_input_w"] - result["exported_w"]
                        + losses["bridge"] + losses["C1"] + losses["input_misc_allowance"])
            self.assertAlmostEqual(result["heat_w"], expected)
            self.assertAlmostEqual(losses["U3_LDO"], 1.7 * (.345 + .025 + .005) + 5 * 33e-6)
            self.assertAlmostEqual(losses["relay_coil"], .30)
            self.assertGreater(losses["buck_stage_including_L1_C9"], result["c9_self_heat_w"])

    def test_external_load_exports_power_and_relay_adds_heat(self):
        no_external = power_budget(.1, 0, 24, 0, ELECTRICAL[0], 0)
        external = power_budget(.1, 0, 24, 0, ELECTRICAL[0], .025)
        relay = power_budget(.1, 2, 24, 0, ELECTRICAL[0], .025)
        self.assertAlmostEqual(external["exported_w"], .0825)
        self.assertGreater(external["heat_w"], no_external["heat_w"])
        self.assertGreater(relay["heat_w"], external["heat_w"])

    def test_each_relay_adds_coil_and_indicator_load(self):
        budgets = [power_budget(.345, count, 24, 0, ELECTRICAL[0])
                   for count in (0, 1, 2)]
        for previous, current in zip(budgets, budgets[1:]):
            self.assertAlmostEqual(current["output_a"] - previous["output_a"], .033)
            self.assertAlmostEqual(current["losses_w"]["relay_coil"]
                                   - previous["losses_w"]["relay_coil"], .150)
            self.assertAlmostEqual(current["losses_w"]["5V_indicators"]
                                   - previous["losses_w"]["5V_indicators"], .015)
            self.assertGreater(current["heat_w"], previous["heat_w"])
        self.assertAlmostEqual(budgets[2]["output_a"], .444033)
        for invalid in (-1, 3, .5, True):
            with self.assertRaises(ValueError):
                power_budget(.1, invalid, 24, 0, ELECTRICAL[0])

    def test_dc_bridge_and_energy(self):
        e = ELECTRICAL[1]
        result = reservoir(20, 0, 2, e)
        current = result["bridge_mean_a"]
        self.assertEqual(result["c1_lf_rms_a"], 0)
        self.assertAlmostEqual(current * result["bus_mean_v"], 2)
        self.assertAlmostEqual(20, result["bus_mean_v"] + 2 * e.diode_drop + current * e.source_ohm)

    def test_ac_time_step_convergence(self):
        for electrical in ELECTRICAL:
            coarse = reservoir(20, 50, 2.6, electrical, 1000)
            fine = reservoir(20, 50, 2.6, electrical, 2000)
            self.assertLess(abs(coarse["bus_min_v"] - fine["bus_min_v"]), .02)
            self.assertLess(abs(coarse["c1_lf_rms_a"] / fine["c1_lf_rms_a"] - 1), .005)
            self.assertLess(coarse["bus_mean_v"], math.sqrt(2) * 20)
            self.assertGreater(coarse["bus_min_v"], 9.5)

    def test_reservoir_matches_independent_ngspice_reference(self):
        # ngspice 47 ideal-switch rectifier, 5 us step; circuit in thermal.md.
        result = reservoir(20, 50, 2.6, ELECTRICAL[1])
        self.assertAlmostEqual(result["bus_min_v"], 15.0768, delta=.01)
        self.assertAlmostEqual(result["bus_mean_v"], 21.1606, delta=.01)
        self.assertAlmostEqual(result["c1_lf_rms_a"], .201731, delta=.001)

    def test_sweep_all_inputs_and_limits(self):
        rows = run_sweep(40, [.345], .025)
        self.assertEqual(len(rows), len(INPUTS) * 3 * 2 * 2 * 5)
        self.assertEqual({row["relays_on"] for row in rows}, {0, 1, 2})
        self.assertTrue(any(r["u3_over_125"] for r in rows))
        self.assertTrue(any(r["caps_over_70"] for r in rows))
        self.assertTrue(all(r["balance_error_w"] < 1e-9 for r in rows))
        self.assertIn("not FEM", report(rows))

    def test_invalid_inputs_and_collapse(self):
        with self.assertRaises(ValueError):
            power_budget(.5, 2, 20, 50, ELECTRICAL[0])
        with self.assertRaises(ValueError):
            reservoir(20, 0, 1000, ELECTRICAL[1])
        with self.assertRaises(ValueError):
            thermal_state(1, 40, COOLING[0], 1000, 1.1)

    def test_cli_creates_reports_and_rejects_nan(self):
        script = Path(__file__).with_name("thermal.py")
        with tempfile.TemporaryDirectory() as directory:
            completed = subprocess.run([sys.executable, str(script), "--esp-ma", "100",
                                        "--external-ma", "0", "--output", directory],
                                       capture_output=True, text=True, check=True)
            self.assertIn("100 | shade", completed.stdout)
            for name in ("report.md", "results.json", "cases.csv"):
                self.assertGreater((Path(directory) / name).stat().st_size, 0)
            invalid = subprocess.run([sys.executable, str(script), "--ambient", "nan"],
                                     capture_output=True, text=True)
            self.assertNotEqual(invalid.returncode, 0)


if __name__ == "__main__":
    unittest.main()
