import unittest
from dataclasses import replace
from antidrone.config import Config, PHOTOS_NEEDED
from antidrone.simulator import Simulation


def run(**kw):
    return Simulation(replace(Config(), **kw), record=False).run()


class T(unittest.TestCase):
    def test_baseline_takes_all_photos(self):
        r = run(scenario="none"); self.assertTrue(r.completed); self.assertEqual(r.photos_valid, PHOTOS_NEEDED); self.assertFalse(r.alarm)

    def test_spoofing_makes_photos_miss_the_target(self):
        r = run(scenario="spoof", intensity=8, duration=70, interlock=False)
        self.assertFalse(r.completed); self.assertLess(r.photos_valid, PHOTOS_NEEDED); self.assertTrue(r.alarm)

    def test_attack_too_late_does_not_stop_mission(self):
        r = run(scenario="spoof", intensity=8, attack_start=80); self.assertTrue(r.completed)

    def test_no_authorization_blocks_engagement(self):
        r = run(scenario="spoof", authorized=False); self.assertFalse(r.engaged); self.assertTrue(r.completed)

    def test_command_authentication_protects_uav(self):
        self.assertTrue(run(scenario="cmd", cmd_auth=True).completed)
        self.assertFalse(run(scenario="cmd", cmd_auth=False).completed)

    def test_reproducible(self):
        self.assertEqual(run(scenario="dos"), run(scenario="dos"))


if __name__ == "__main__":
    unittest.main()
