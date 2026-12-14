"""Parser tests against synthetic device pages."""

from datetime import date, datetime
import importlib.util
from pathlib import Path
import sys
import unittest

FIXTURES = Path(__file__).parent / "fixtures"


def _load_parser():
    """Load the parser without starting the Home Assistant integration."""
    root = Path(__file__).resolve().parents[1]
    component = root / "custom_components" / "melag"

    homeassistant = type(sys)("homeassistant")
    homeassistant_const = type(sys)("homeassistant.const")

    class Platform:
        """Stand-in for the Home Assistant platform enum."""

        SENSOR = "sensor"
        BINARY_SENSOR = "binary_sensor"

    homeassistant_const.Platform = Platform
    sys.modules["homeassistant"] = homeassistant
    sys.modules["homeassistant.const"] = homeassistant_const

    package_root = type(sys)("custom_components")
    package_root.__path__ = [str(root / "custom_components")]
    package = type(sys)("custom_components.melag")
    package.__path__ = [str(component)]
    package.__package__ = "custom_components.melag"
    sys.modules["custom_components"] = package_root
    sys.modules["custom_components.melag"] = package

    def _load(name: str):
        spec = importlib.util.spec_from_file_location(
            f"custom_components.melag.{name}",
            component / f"{name}.py",
        )
        module = importlib.util.module_from_spec(spec)
        assert spec is not None
        assert spec.loader is not None
        module.__package__ = "custom_components.melag"
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        return module

    _load("const")
    progress_module = _load("progress")
    return _load("parser"), progress_module


parser, progress = _load_parser()


def _read(name: str) -> str:
    return parser.decode_html((FIXTURES / name).read_bytes()).replace("\r\n", "\n")


class ParserTest(unittest.TestCase):
    """Synthetic pages plus a few states the example pages do not contain."""

    def test_vacuklav_standby(self) -> None:
        """Parse the synthetic Vacuklav pages while the autoclave is idle."""
        data = parser.parse_device(
            _read("vacuklav_index.html"),
            _read("vacuklav_standby.html"),
            _read("vacuklav_status.html"),
        )
        self.assertEqual(data.device_type, parser.DEVICE_AUTOCLAVE)
        self.assertEqual(data.model, "Vacuklav 40-B")
        self.assertEqual(data.serial, "000000-B0001")
        self.assertEqual(data.firmware, "V3.100")
        self.assertEqual(data.state, parser.STATE_IDLE)
        self.assertEqual(data.program, "Universal-Programm")
        self.assertIsNone(data.warning_code)
        self.assertEqual(data.page_marker, "STANDBY")
        self.assertEqual(data.device_time, datetime(2024, 1, 1, 8, 0))
        self.assertEqual(data.info["year"], "2024")
        self.assertEqual(data.info["parameter_version"], "V3.100")
        self.assertEqual(data.info["ui_version"], "V3.200")
        self.assertAlmostEqual(data.values["chamber_temperature"], 70.0)
        self.assertAlmostEqual(data.values["chamber_pressure"], 0.0)
        self.assertAlmostEqual(data.values["temperature_tkp"], 70.0)
        self.assertAlmostEqual(data.values["temperature_tma"], 100.0)
        self.assertAlmostEqual(data.values["temperature_tkw"], 40.0)
        self.assertAlmostEqual(data.values["chamber_pressure_absolute"], 1000)
        self.assertAlmostEqual(data.values["air_pressure"], 1000)
        self.assertIsNone(data.values["conductivity"])
        self.assertAlmostEqual(data.values["rinse_value"], 10)
        self.assertAlmostEqual(data.values["rinse_value_2"], 20)
        self.assertEqual(data.values["rinse_count"], 3)
        self.assertAlmostEqual(data.values["power_on_hours"], 100)
        self.assertAlmostEqual(data.values["process_hours"], 50)
        self.assertAlmostEqual(data.values["voltage"], 230)
        self.assertAlmostEqual(data.values["current"], 1.0)
        self.assertEqual(data.values["batch_day"], 1)
        self.assertEqual(data.values["batch_total"], 10)
        self.assertEqual(data.values["batch_success"], 9)
        self.assertEqual(data.values["maintenance_counter"], 9)
        self.assertEqual(data.values["maintenance_date"], date(2024, 6, 1))
        self.assertEqual(data.values["protocols_used"], 5)
        self.assertEqual(data.values["protocols_free"], 10)
        self.assertNotIn("heatsink_temperature", data.values)

    def test_melatherm_warning(self) -> None:
        """Parse the synthetic MELAtherm pages during a warning."""
        data = parser.parse_device(
            _read("melatherm_index.html"),
            _read("melatherm_standby.html"),
            _read("melatherm_status.html"),
            _read("melatherm_inout.html"),
        )
        self.assertEqual(data.device_type, parser.DEVICE_MELATHERM)
        self.assertEqual(data.model, "MELAtherm 10-DTA")
        self.assertEqual(data.serial, "000000-DTA0001")
        self.assertEqual(data.firmware, "V1.100")
        self.assertEqual(data.state, parser.STATE_WARNING)
        self.assertEqual(data.warning_code, "W100")
        self.assertIn("Beispiel", data.message or "")
        self.assertEqual(data.program, "Universal-Programm")
        self.assertIsNone(data.page_marker)
        self.assertEqual(data.device_time, datetime(2024, 1, 1, 8, 15))
        self.assertEqual(data.info["year"], "2020")
        self.assertAlmostEqual(data.values["chamber_temperature"], 60)
        self.assertAlmostEqual(data.values["chamber_temperature_protocol"], 55)
        self.assertAlmostEqual(data.values["heatsink_temperature"], 40)
        self.assertAlmostEqual(data.values["drying_temperature"], 70)
        self.assertAlmostEqual(data.values["rinse_pressure"], 0)
        self.assertAlmostEqual(data.values["level_pressure"], 0)
        self.assertAlmostEqual(data.values["liquor_amount"], 0)
        self.assertAlmostEqual(data.values["conductivity_sump"], 1.5)
        self.assertIsNone(data.values["conductivity_inlet"])
        self.assertAlmostEqual(data.values["a0"], 3000)
        self.assertAlmostEqual(data.values["voltage"], 230)
        self.assertAlmostEqual(data.values["current"], 0.2)
        self.assertAlmostEqual(data.values["frequency"], 50)
        self.assertEqual(data.values["batch_day"], 2)
        self.assertEqual(data.values["batch_total"], 20)
        self.assertEqual(data.values["batch_success"], 18)
        self.assertEqual(data.values["maintenance_counter"], 10)
        self.assertEqual(data.values["maintenance_date"], date(2024, 6, 1))
        self.assertEqual(data.values["protocols_used"], 3)
        self.assertEqual(data.values["protocols_free"], 7)
        self.assertNotIn("remaining_minutes", data.values)
        self.assertNotIn("temperature_tkp", data.values)
        self.assertNotIn("Störung", data.state)

    def test_running_page_uses_marker_and_display(self) -> None:
        """A running program is taken from the state marker and the blue display."""
        standby = _read("vacuklav_standby.html")
        standby = standby.replace("STATE: STANDBY", "STATE: RUNNING")
        running_display = (
            '<td class="weiss" ><font id="T_BoxNote_ProgrammLauf">'
            "Programm läuft</font></td>"
        )
        standby = standby.replace(
            '<td class="weiss" >    </td>',
            running_display,
        )
        standby = standby.replace(
            "</tbody></table>",
            '<tr><td><font id="T_ValueName_Plateauzeit">Plateauzeit</font></td>'
            "<td>8 Min.</td></tr></tbody></table>",
        )
        data = parser.parse_device(
            _read("vacuklav_index.html"),
            standby,
            _read("vacuklav_status.html"),
        )
        self.assertEqual(data.state, parser.STATE_RUNNING)
        self.assertEqual(data.program, "Universal-Programm")
        self.assertIn("Programm läuft", data.message or "")
        self.assertAlmostEqual(data.values["plateau_time"], 8)
        self.assertNotIn("elapsed_minutes", data.values)
        self.assertNotIn("remaining_minutes", data.values)

    def test_running_vacuklav_countdown(self) -> None:
        """The autoclave display counts up, and a phase row counts down."""
        data = parser.parse_device(
            _read("vacuklav_index.html"),
            _read("vacuklav_running.html"),
            _read("vacuklav_status.html"),
        )
        self.assertEqual(data.state, parser.STATE_RUNNING)
        self.assertEqual(data.program, "Schnell-Programm B")
        self.assertEqual(data.values["elapsed_minutes"], 12)
        self.assertEqual(data.values["remaining_minutes"], 6)
        self.assertEqual(data.values["partial_cycle"], "Trocknen")
        self.assertIn("Programm läuft 12 Min.", data.message or "")
        self.assertEqual(progress.progress_from_times(12, 6), 67)
        self.assertNotIn("T_Web_Programmschritte", data.unmapped)

        steril = _read("vacuklav_running.html").replace(
            "Zeit bis Trocknungsende:",
            "Zeit bis Sterilisationsende:",
        )
        steril_data = parser.parse_device(
            _read("vacuklav_index.html"),
            steril,
            _read("vacuklav_status.html"),
        )
        self.assertEqual(steril_data.values["remaining_minutes"], 6)

    def test_finished_vacuklav_is_not_running(self) -> None:
        """The end marker contains PROG but means the program is over."""
        data = parser.parse_device(
            _read("vacuklav_index.html"),
            _read("vacuklav_finished.html"),
            _read("vacuklav_status.html"),
        )
        self.assertEqual(data.state, parser.STATE_FINISHED)
        self.assertNotEqual(data.state, parser.STATE_RUNNING)
        self.assertEqual(data.page_marker, "PROGLAUF_ENDE")
        self.assertEqual(data.program, "Schnell-Programm B")
        self.assertEqual(data.message, "Programm erfolgreich beendet.")
        self.assertEqual(data.device_time, datetime(2024, 1, 1, 9, 30))
        self.assertIsNone(data.values.get("remaining_minutes"))
        self.assertIsNone(data.values.get("elapsed_minutes"))
        self.assertEqual(data.values["batch_total"], 11)
        self.assertEqual(data.values["batch_day"], 2)
        self.assertAlmostEqual(data.values["chamber_temperature"], 85.5)
        self.assertAlmostEqual(data.values["chamber_pressure"], 0.02)
        cycle = progress.CycleProgress()
        self.assertEqual(cycle.update(data.state, None), 100)

    def test_end_marker_outranks_leftover_running_text(self) -> None:
        """A running line left on the end page does not restart the program."""
        finished = _read("vacuklav_finished.html").replace(
            "</table>\n\n</tbody>",
            '<tr><td class="weiss" ><font id="T_BoxNote_ProgrammLauf">'
            "Programm läuft</font>&nbsp;30&nbsp;Min.</td></tr>\n</table>\n\n</tbody>",
            1,
        )
        self.assertIn("T_BoxNote_ProgrammLauf", finished)
        data = parser.parse_device(
            _read("vacuklav_index.html"),
            finished,
            _read("vacuklav_status.html"),
        )
        self.assertEqual(data.state, parser.STATE_FINISHED)
        self.assertNotIn("elapsed_minutes", data.values)

    def test_end_marker_variants(self) -> None:
        """Every end marker spelling maps to finished, a program marker to running."""
        for marker in ("PROGLAUF_ENDE", "PROG_END", "PROGRAM_FINISHED", "END"):
            with self.subTest(marker=marker):
                self.assertEqual(
                    parser._state_from_marker(marker), parser.STATE_FINISHED
                )
        self.assertEqual(
            parser._state_from_marker("PROGLAUF_PROG"), parser.STATE_RUNNING
        )

    def test_parse_date_formats(self) -> None:
        """German, short and ISO dates parse; placeholders and nonsense do not."""
        self.assertEqual(parser.parse_date("01.06.2024"), date(2024, 6, 1))
        self.assertEqual(parser.parse_date(" 1.6.2024 "), date(2024, 6, 1))
        self.assertEqual(parser.parse_date("01.06.24"), date(2024, 6, 1))
        self.assertEqual(parser.parse_date("2024-06-01"), date(2024, 6, 1))
        self.assertEqual(parser.parse_date("<b>01.06.2024</b>"), date(2024, 6, 1))
        for raw in ("", "---", "--.--.----", "31.02.2024", "00.00.0000", "V3.100"):
            with self.subTest(raw=raw):
                self.assertIsNone(parser.parse_date(raw))

    def test_malformed_maintenance_date_is_left_out(self) -> None:
        """An unreadable maintenance date gives no value instead of raw text."""
        status = _read("vacuklav_status.html").replace("01.06.2024", "--.--.----")
        data = parser.parse_device(
            _read("vacuklav_index.html"),
            _read("vacuklav_standby.html"),
            status,
        )
        self.assertIsNone(data.values.get("maintenance_date"))

    def test_software_dates_are_iso(self) -> None:
        """Firmware, parameter and UI dates become ISO dates for attributes."""
        status = _read("vacuklav_status.html").replace(
            "</table>\n</td><td>",
            '<tr><td><font id="T_Web_VersionFirmwareDate">Datum</font></td>'
            "<td>01.01.2024</td></tr>"
            '<tr><td><font id="T_Web_VersionBoDate">Datum</font></td>'
            "<td>---</td></tr>"
            "</table>\n</td><td>",
            1,
        )
        data = parser.parse_device(
            _read("vacuklav_index.html"),
            _read("vacuklav_standby.html"),
            status,
        )
        self.assertEqual(data.info["firmware_date"], "2024-01-01")
        self.assertNotIn("ui_date", data.info)

    def test_fault_text_outranks_standby_marker(self) -> None:
        """A not-sterile message outranks the standby marker."""
        fault_display = (
            '<td class="weiss" ><font id="T_Web_NotSterile">'
            "Beladung NICHT steril!</font></td>"
        )
        standby = _read("vacuklav_standby.html").replace(
            '<td class="weiss" >    </td>',
            fault_display,
        )
        data = parser.parse_device(
            _read("vacuklav_index.html"),
            standby,
            _read("vacuklav_status.html"),
        )
        self.assertEqual(data.state, parser.STATE_FAULT)
        self.assertEqual(data.page_marker, "STANDBY")

    def test_help_text_is_not_a_fault(self) -> None:
        """The MELAtherm hint contains the word Störung and must stay a warning."""
        data = parser.parse_device(
            _read("melatherm_index.html"),
            _read("melatherm_standby.html"),
            _read("melatherm_status.html"),
            _read("melatherm_inout.html"),
        )
        self.assertEqual(data.state, parser.STATE_WARNING)

    def test_rejects_unrelated_html(self) -> None:
        """Pages from other devices are refused."""
        with self.assertRaises(parser.NotMelagDevice):
            parser.parse_device("<html><title>Router</title></html>", "", "")

    def test_invalid_conductivity_is_not_the_raw_adc_value(self) -> None:
        """A lone dash means no reading, even when raw ADC numbers follow it."""
        number, unit = parser.parse_number("- µS/cm (1.5, 2.5)")
        self.assertIsNone(number)
        self.assertEqual(unit, "µS/cm")

    def test_german_decimal_and_milliampere(self) -> None:
        """German decimals and explicit units survive parsing."""
        number, unit = parser.parse_number("67,9°C")
        self.assertAlmostEqual(number, 67.9)
        self.assertEqual(unit, "°C")
        number, unit = parser.parse_number("1500 mA")
        self.assertAlmostEqual(number, 1500)
        self.assertEqual(unit, "mA")
        number, unit = parser.parse_number("0,00 bar")
        self.assertAlmostEqual(number, 0.0)
        self.assertEqual(unit, "bar")

    def test_running_melatherm_clock_line(self) -> None:
        """A running MELAtherm heading carries elapsed and remaining minutes."""
        standby = (
            "<html><body>"
            "<h1>Universal-Programm</h1>"
            '<h1><font id="#5073">läuft seit</font>&nbsp;20&nbsp;'
            '<font id="#5094">noch</font>&nbsp;48</h1>'
            '<table><tr><td><font id="#5076">Haltezeit</font></td>'
            "<td>--:-- min</td></tr></table>"
            "</body></html>"
        )
        inout = (
            "<table>"
            "<tr><td>Programm / Program:</td><td>Universal-Programm</td></tr>"
            "<tr><td>noch / still:</td><td>48</td></tr>"
            "<tr><td>Teilzyklus / Partial cycle:</td><td>Reinigen</td></tr>"
            "</table>"
        )
        data = parser.parse_device(
            _read("melatherm_index.html"),
            standby,
            _read("melatherm_status.html"),
            inout,
        )
        self.assertEqual(data.state, parser.STATE_RUNNING)
        self.assertEqual(data.program, "Universal-Programm")
        self.assertEqual(data.values["elapsed_minutes"], 20)
        self.assertEqual(data.values["remaining_minutes"], 48)
        self.assertEqual(data.values["partial_cycle"], "Reinigen")
        self.assertIsNone(data.values.get("hold_time"))
        self.assertNotIn("läuft", data.message or "")
        self.assertEqual(progress.progress_from_times(20, 48), 29)

    def test_decode_falls_back_to_windows_1252(self) -> None:
        """A raw ü, which is not valid UTF-8, is still readable."""
        self.assertEqual(
            parser.decode_html("unterstützt".encode("cp1252")),
            "unterstützt",
        )


class ProgressTest(unittest.TestCase):
    """Progress is only a percent after the countdown has moved."""

    def test_percent_starts_after_the_remaining_time_drops(self) -> None:
        """The first remaining value is the duration, not zero percent."""
        cycle = progress.CycleProgress()
        self.assertIsNone(cycle.update(parser.STATE_RUNNING, 40))
        self.assertIsNone(cycle.update(parser.STATE_RUNNING, 40))
        self.assertEqual(cycle.update(parser.STATE_RUNNING, 30), 25)
        self.assertEqual(cycle.update(parser.STATE_RUNNING, 0), 100)

    def test_a_longer_countdown_starts_a_new_run(self) -> None:
        """A remaining time above the remembered duration is a new program."""
        cycle = progress.CycleProgress()
        cycle.update(parser.STATE_RUNNING, 40)
        cycle.update(parser.STATE_RUNNING, 30)
        self.assertIsNone(cycle.update(parser.STATE_RUNNING, 50))

    def test_idle_clears_the_run_and_finished_is_complete(self) -> None:
        """Leaving the run drops the remembered duration."""
        cycle = progress.CycleProgress()
        cycle.update(parser.STATE_RUNNING, 40)
        cycle.update(parser.STATE_RUNNING, 20)
        self.assertIsNone(cycle.update(parser.STATE_IDLE, None))
        self.assertEqual(cycle.update(parser.STATE_FINISHED, None), 100)
        self.assertIsNone(cycle.update(parser.STATE_RUNNING, None))


if __name__ == "__main__":
    unittest.main()
