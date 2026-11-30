import unittest
from unittest.mock import patch

import run_energy_saver as energy


class ToggleTests(unittest.TestCase):
    @patch.object(energy, "publish_energy_state")
    @patch.object(energy, "read_energy_state", side_effect=[energy.OFF, energy.OFF, energy.ON])
    @patch.object(energy.time, "sleep")
    def test_turns_on_and_waits_for_confirmation(self, _sleep, _read, publish):
        self.assertEqual(energy.run_energy_toggle(), (True, ""))
        publish.assert_called_once_with(energy.ON)

    @patch.object(energy, "publish_energy_state")
    @patch.object(energy, "read_energy_state", side_effect=[energy.ON, energy.OFF])
    def test_turns_off(self, _read, publish):
        self.assertEqual(energy.run_energy_toggle(), (True, ""))
        publish.assert_called_once_with(energy.OFF)

    @patch.object(energy, "publish_energy_state", side_effect=OSError("denied"))
    @patch.object(energy, "read_energy_state", return_value=energy.ON)
    def test_reports_publish_failure(self, _read, _publish):
        success, message = energy.run_energy_toggle()
        self.assertFalse(success)
        self.assertIn("denied", message)

    @patch.object(energy, "publish_energy_state")
    @patch.object(energy, "read_energy_state", return_value=energy.ON)
    @patch.object(energy.time, "monotonic", side_effect=[0, 4])
    def test_reports_unconfirmed_change(self, _clock, _read, _publish):
        success, message = energy.run_energy_toggle()
        self.assertFalse(success)
        self.assertIn("did not confirm", message)

    @patch.object(energy.winreg, "QueryValueEx", return_value=(99, energy.winreg.REG_DWORD))
    @patch.object(energy.winreg, "OpenKey")
    def test_rejects_unknown_state(self, _open, _query):
        with self.assertRaises(ValueError):
            energy.read_energy_state()


if __name__ == "__main__":
    unittest.main()
