"""Repeat/gap provenance contracts and actual-source native integration fixture."""
from pathlib import Path
import unittest

from build_calibration_wrap_host_probe import build

PACKAGE = Path(__file__).resolve().parents[2] / "jsfx" / "bloomscope"


def body(source, name):
    return source.split(f"function {name}(", 1)[1].split("\nfunction ", 1)[0]


class CalibrationWrapTests(unittest.TestCase):
    def test_native_fixture_uses_actual_joint_pipeline_and_isolated_context(self):
        probe = build()
        for name in ("capture_block", "cal_block", "loop_block", "midi_block",
                     "loop_sample_boundary", "cal_sample", "capture_sample"):
            self.assertIn(f"function {name}(", probe)
        self.assertIn("options:gmem=BloomScope_Calibration_Wrap_Probe_v1", probe)
        self.assertNotIn("options:gmem=BloomScope_Loop_v1", probe)
        self.assertNotRegex(probe, r"\bsrate\b|\bsamplesblock\b|\bplay_position\b|\bplay_state\b")
        self.assertEqual(probe.count("\n@init\n"), 1)
        self.assertIn("gmem[0]=983251", probe)

    def test_native_fixture_checks_both_wrap_delivery_orders_and_safe_seek_fallback(self):
        probe = build()
        for token in (
            "on1=scene>=3 ? 3840 : 4096", "seek_scene(scene_index)",
            "scene==7 ? 96 : scene==8 ? 4800 : 0", "begin(pp,scene==9)",
            "check(cal_snap_field(0,13)==5)", "exclusion=scene==7 ? 1 : scene==8 ? 0 : 5",
            "check(loop_splits==0)", "cal_batch_metric(1,3)<0", "scene_index<10",
        ):
            self.assertIn(token, probe)

    def test_unobserved_gap_is_not_mislabeled_as_proven_noisy_audio(self):
        engine = (PACKAGE / "bloomscope_calibration.jsfx-inc").read_text()
        self.assertIn("cal_lead_unknown", engine)
        self.assertIn("cal_running && cal_prev_running", body(engine, "cal_interrupt"))
        self.assertIn("cal_lead_unknown ? 5 : 1", body(engine, "cal_event"))
        self.assertIn("cal_lead_unknown = 0", body(engine, "cal_reset_data"))
        sample = body(engine, "cal_sample")
        self.assertIn("cal_prequiet >= cal_baseline_samples", sample)
        self.assertIn("cal_lead_unknown = 0", sample)
        # Unknown provenance never grants eligibility or fabricates a baseline.
        self.assertNotIn("cal_lead_unknown", body(engine, "cal_metric"))
        self.assertIn("flags & CAL_BAD ? -1", body(engine, "cal_metric"))
        self.assertIn("CAL_BAD | CAL_BASELINE_UNVERIFIED", body(engine, "cal_batch_metric"))

    def test_gap_diagnostic_directs_repeat_users_to_explicit_helper(self):
        timing = (PACKAGE / "bloomscope_timing.jsfx-inc").read_text()
        state = body(timing, "timing_state")
        self.assertIn('exclusion == 5 ? "Context missing"', state)
        self.assertIn("bloomscope_loop_companion.lua", state)
        self.assertIn("Time jump", state)
        self.assertIn("Timing context missing", body(timing, "timing_footer"))
        self.assertNotIn("sliderchange(", state)
        self.assertNotIn("cal_put(", state)


if __name__ == "__main__":
    unittest.main()
