from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import sys
import unittest
from unittest import mock


os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
PROJECT_DIR = Path(__file__).resolve().parents[1]
LOADER = importlib.machinery.SourceFileLoader(
    "service_shift", str(PROJECT_DIR / "service-shift")
)
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
service_shift = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = service_shift
LOADER.exec_module(service_shift)


class ServiceParsingTests(unittest.TestCase):
    def test_loaded_and_installed_services_are_merged(self) -> None:
        units = json.dumps(
            [
                {
                    "unit": "example.service",
                    "active": "active",
                    "sub": "running",
                    "description": "Example service",
                }
            ]
        )
        files = json.dumps(
            [
                {"unit_file": "example.service", "state": "enabled"},
                {"unit_file": "quiet.service", "state": "disabled"},
                {"unit_file": "template@.service", "state": "disabled"},
            ]
        )
        services = service_shift.parse_services(units, files)
        self.assertEqual([item.name for item in services], ["example.service", "quiet.service"])
        self.assertEqual(services[0].state_label, "Active (running)")
        self.assertEqual(services[0].unit_file_state, "enabled")
        self.assertEqual(services[1].state_label, "Inactive")

    def test_unknown_json_is_rejected(self) -> None:
        with self.assertRaises(service_shift.ServiceShiftError):
            service_shift.parse_services("not-json", "[]")

    def test_unit_validation_blocks_option_and_shell_injection(self) -> None:
        self.assertEqual(
            service_shift.validate_unit_name("ssh@host.service"), "ssh@host.service"
        )
        for value in ("--system.service", "bad name.service", "name;id.service", "x.timer"):
            with self.subTest(value=value), self.assertRaises(
                service_shift.ServiceShiftError
            ):
                service_shift.validate_unit_name(value)


class CommandTests(unittest.TestCase):
    def test_scope_is_an_explicit_fixed_argument(self) -> None:
        self.assertEqual(
            service_shift.systemctl_arguments("system", "status", "demo.service"),
            [service_shift.SYSTEMCTL, "status", "demo.service"],
        )
        self.assertEqual(
            service_shift.systemctl_arguments("user", "status", "demo.service"),
            [service_shift.SYSTEMCTL, "--user", "status", "demo.service"],
        )

    @mock.patch.object(service_shift, "run_systemctl", return_value="")
    def test_actions_are_allowlisted(self, run_systemctl: mock.Mock) -> None:
        service_shift.perform_action("system", "demo.service", "restart")
        run_systemctl.assert_called_once_with("system", "restart", "demo.service")
        with self.assertRaises(service_shift.ServiceShiftError):
            service_shift.perform_action("system", "demo.service", "edit")

    def test_terminal_preview_uses_normal_systemctl_syntax(self) -> None:
        self.assertEqual(
            service_shift.display_command("user", "status", "demo.service"),
            "systemctl --user status demo.service",
        )


class UserInterfaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.application = service_shift.qt_application()

    def test_layout_uses_separate_cards_and_no_persistent_profile_controls(self) -> None:
        window = service_shift.ServiceWindow(autoload=False)
        self.assertEqual(window.find_group.title(), "Find services")
        self.assertEqual(window.services_group.title(), "Services")
        self.assertEqual(window.details_group.title(), "Selected service")
        self.assertGreaterEqual(window.minimumWidth(), 900)
        margins = window.main_layout.contentsMargins()
        self.assertEqual(
            (margins.left(), margins.top(), margins.right(), margins.bottom()),
            (20, 18, 20, 16),
        )
        self.assertNotIn("save", " ".join(button.text().lower() for button in window.action_buttons.values()))
        window.close()

    def test_service_selection_shows_inspection_command(self) -> None:
        window = service_shift.ServiceWindow(autoload=False)
        window.services_loaded(
            [
                service_shift.ServiceUnit(
                    "demo.service", "Demo", "active", "running", "enabled"
                )
            ]
        )
        window.table.selectRow(0)
        self.assertEqual(window.selected_name.text(), "demo.service")
        self.assertEqual(
            window.command_preview.text(), "systemctl status demo.service"
        )
        window.close()


if __name__ == "__main__":
    unittest.main()
