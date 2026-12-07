"""Response calibration contracts and actual-source probe generation.

Source checks protect architecture; the generated probe must separately execute
in REAPER to establish native EEL2 behavior. No Python check claims host accuracy.
"""
from pathlib import Path
import re
import unittest

from build_calibration_host_probe import build

SRC = Path(__file__).resolve().parents[2] / "bloomscope"


class CalibrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main = (SRC / "bloomscope.jsfx").read_text()
        cls.engine = (SRC / "bloomscope_calibration.jsfx-inc").read_text()

    def test_fixed_storage_and_detector_scratch_precede_audio_ring(self):
        engine = self.engine
        self.assertIn("CAL_FIELDS = 40", engine)
        self.assertIn("CAL_CAPACITY = 512", engine)
        self.assertIn("CAL_QUEUE = 4096", engine)
        self.assertIn("CAL_RMS_CAPACITY = 32768", engine)
        self.assertIn("MEM_CAL_RMS = MEM_CAL_STATS + 16", engine)
        self.assertIn("MEM_CAL_VISIBLE = MEM_CAL_RMS + CAL_RMS_CAPACITY * 2", engine)
        self.assertIn("MEM_CAL_MARK_Y=MEM_CAL_NOTE_TRIAL+MIDI_CAPACITY",engine)
        self.assertIn("MEM_CAL_MARK_TIME=MEM_CAL_MARK_Y+CAL_CAPACITY*4",engine)
        self.assertIn("MEM_CAL_CHECKPOINT=MEM_CAL_MARK_TIME+CAL_CAPACITY*4", engine)
        self.assertIn("MEM_CAL_END=MEM_CAL_CHECKPOINT+CAL_FIELDS", engine)
        self.assertIn("landmark_init(MEM_CAL_END)", self.main)
        self.assertIn("MEM_CAPTURE_BASE = MEM_GUI_END", self.main)
        # The audio-thread checkpoint is a single record, disjoint from all
        # GUI marker scratch and the following landmark/audio allocation.
        spans = []
        end = 0
        for size in (512 * 40, 512 * 40, 4096 * 4, 2048, 512 * 4,
                     16, 32768 * 2, 512, 4096, 512 * 4, 512 * 4, 40):
            spans.append((end, end + size))
            end += size
        self.assertTrue(all(a[1] == b[0] for a, b in zip(spans, spans[1:])))
        self.assertEqual(end, 135736)

    def test_sample_rate_dependent_rms_has_fixed_capacity(self):
        self.assertIn("min(CAL_RMS_CAPACITY, max(1, ceil(CAL_CREST_RMS_MS * srate / 1000)))", self.engine)
        self.assertIn("cal_rms_pos = (cal_rms_pos + 1) % cal_rms_n", self.engine)
        self.assertIn("cal_rms_l += lp - mem[i]", self.engine)
        self.assertIn("cal_rms_r += rp - mem[i + 1]", self.engine)
        self.assertNotIn("file_open(", self.engine)

    def test_audio_writer_and_guarded_snapshot(self):
        for token in ("atomic_add(cal_revision, 1)", "rev % 2 == 0",
                      "rev == atomic_get(cal_revision)", "memcpy(MEM_CAL_SNAP, MEM_CAL_TRIAL",
                      "g_cal_summary_rev = summary", "g_cal_onset_db = cal_onset_db",
                      "g_cal_last_t = cal_last_t"):
            self.assertIn(token, self.engine)
        self.assertIn("cal_frame_ok = snapshot_calibration()", self.main)
        timing = (SRC / "bloomscope_timing.jsfx-inc").read_text()
        self.assertNotIn("cal_put(", timing)

    def test_output_is_forwarded_before_analysis(self):
        self.assertLess(self.main.index("midisend(midi_offset"), self.main.index("cal_queue_event(midi_offset"))
        self.assertIn("midi_bus == 0 ? cal_queue_event", self.main)
        self.assertNotIn("midisend(", self.engine)
        self.assertNotIn("midirecv(", self.engine)
        self.assertNotRegex(self.main, r"(?m)^\s*spl[01]\s*=")

    def test_invalid_analysis_offsets_fail_closed_until_reset(self):
        for token in ("offset >= 0 && offset < samplesblock",
                      "offset >= mem[MEM_CAL_QUEUE + (cal_queue_n - 1) * 4]",
                      "cal_skipped += 1; cal_queue_lost = 1", "isolated = !cal_queue_lost",
                      "cal_skipped = 0; cal_queue_lost = 0"):
            self.assertIn(token, self.engine)

    def test_parameter_slots_are_preserved_and_onset_is_appended(self):
        sliders = re.findall(r"(?m)^slider(\d+):", self.main)
        self.assertEqual(sliders, [str(i) for i in range(1, 22)])
        self.assertIn("slider14:-60<-96,-6,1>-Quiet threshold (dBFS)", self.main)
        self.assertIn("slider15:500<10,5000,10>-First peak search window (ms)", self.main)
        self.assertIn("slider21:-60<-96,-6,1>-Onset threshold (dBFS)", self.main)

    def test_baseline_is_independent_of_quiet_settings(self):
        self.assertIn("CAL_BASELINE_MS = 50", self.engine)
        self.assertIn("verified = cal_prequiet >= cal_baseline_samples", self.engine)
        self.assertIn("amp < cal_onset_threshold ? cal_prequiet += 1", self.engine)
        event = self.engine.split("function cal_event(", 1)[1].split("function cal_envelope", 1)[0]
        self.assertNotIn("cal_prequiet >= cal_quiet_samples", event)
        self.assertIn("CAL_BASELINE_UNVERIFIED", event)

    def test_onset_threshold_does_not_share_quiet_crossing(self):
        sample = self.engine.split("function cal_sample(", 1)[1].split("function snapshot_calibration", 1)[0]
        self.assertIn("amp >= cal_onset_threshold && !(flags & CAL_SEEN)", sample)
        self.assertIn("cal_mode && cal_waiting_latest && amp >= cal_onset_threshold", sample)
        self.assertIn("amp < cal_threshold", sample)
        self.assertIn("flags |= CAL_AUDIO_EXCURSION", sample)
        self.assertIn("(flags & CAL_AUDIO_EXCURSION) && cal_below >= cal_quiet_samples", sample)

    def test_all_measurement_changes_reset_batch_only(self):
        reset = self.engine.split("function cal_reset_data()", 1)[1].split("function cal_init", 1)[0]
        self.assertNotIn("capture_reset(", reset)
        self.assertNotIn("midi_reset(", reset)
        self.assertIn("slider21 != cal_onset_db", self.engine)
        self.assertIn("slider19 != cal_mode", self.engine)
        self.assertIn("changed || slider17", self.engine)

    def test_gesture_rest_is_independent_of_quiet_confirmation(self):
        self.assertIn("CAL_MIDI_REST_MS = 50", self.engine)
        self.assertIn("cal_clock - cal_last_off_clock >= cal_rest_samples ? cal_finish(9)", self.engine)
        self.assertNotIn("cal_clock - cal_last_off_clock >= cal_quiet_samples", self.engine)
        self.assertIn("cal_last_off_clock = cal_clock", self.engine)

    def test_first_crest_profile_is_explicit_and_display_independent(self):
        for token in ("CAL_CREST_RMS_MS = 20", "CAL_CREST_RISE_DB = 3",
                      "CAL_CREST_DROP_DB = 3", "CAL_CREST_DROP_MS = 10",
                      "CAL_CREST_FLAT_DB = 0.5", "CAL_CREST_FLAT_MS = 100"):
            self.assertIn(token, self.engine)
        envelope = self.engine.split("function cal_envelope(", 1)[1].split("function cal_sample(", 1)[0]
        self.assertNotRegex(envelope, r"slider[356]\b")
        self.assertIn("cal_env_tick % 32 == 0", envelope)
        self.assertIn("cal_env_amp = max(cal_env_l, cal_env_r)", envelope)
        self.assertIn("cal_clock - cal_onset_clock >= cal_peak_samples", envelope)
        self.assertIn("cal_put(k, 28, cause)", envelope)

    def test_first_peak_time_is_candidate_not_confirmation(self):
        crest = self.engine.split("function cal_first_update(", 1)[1].split("function cal_sample(", 1)[0]
        self.assertIn("cal_put(k, 24, cause == 1 ? cal_crest_t : cal_flat_t)", crest)
        self.assertNotIn("cal_put(k, 24, t)", crest)
        self.assertIn("flags |= CAL_FIRST_DONE", crest)

    def test_maximum_covers_whole_response_not_initial_window(self):
        sample = self.engine.split("function cal_sample(", 1)[1].split("function snapshot_calibration", 1)[0]
        self.assertIn("!(flags & CAL_QUIET) && amp > cal_field(k, 9)", sample)
        self.assertNotIn("elapsed < cal_peak_samples", sample)
        self.assertIn("cal_put(k, 6, t)", sample)
        self.assertIn("flags | CAL_PEAK_DONE | CAL_FIRST_SEARCH_DONE", self.engine)
        finish = self.engine.split("function cal_finish(", 1)[1].split("function cal_complete", 1)[0]
        self.assertNotIn("flags | CAL_PEAK_DONE", finish)
        self.assertIn("cal_put(cal_active, 29", finish)

    def test_confirmed_quiet_restores_candidate_maximum(self):
        sample = self.engine.split("function cal_sample(", 1)[1].split("function snapshot_calibration", 1)[0]
        self.assertLess(sample.index("cal_put(k, 32, cal_field(k, 6))"), sample.index("amp > cal_field(k, 9)"))
        self.assertIn("cal_put(k, 7, cal_below_t)", sample)
        self.assertIn("cal_put(k, 6, cal_field(k, 32))", sample)
        self.assertIn("cal_field(k, 24) >= cal_below_t", sample)

    def test_first_peak_acceptance_obeys_already_confirmed_quiet(self):
        crest = self.engine.split("function cal_first_update(", 1)[1].split("function cal_sample(", 1)[0]
        self.assertIn("(cause == 1 ? cal_crest_t : cal_flat_t) < cal_field(k, 7)", crest)
        metrics = self.engine.split("function cal_metric(", 1)[1]
        self.assertIn("(!(flags & CAL_QUIET) || first < quiet)", metrics)
        self.assertIn("pulse_end = pass == 0 ? 6244 : 7000", build())

    def test_interruption_clears_measurement_rms_not_completed_trials(self):
        interrupt = self.engine.split("function cal_interrupt(", 1)[1].split("function cal_reset_data", 1)[0]
        self.assertIn("cal_reset_envelope()", interrupt)
        self.assertNotIn("cal_reset_data()", interrupt)
        self.assertNotIn("cal_count = 0", interrupt)
        self.assertIn("probe_boundary_segment(1)", build())

    def test_late_or_early_quiet_never_invents_zero_release(self):
        metrics = self.engine.split("function cal_metric(", 1)[1]
        for token in ("flags & CAL_OFF_SOUND", "!(flags & CAL_LATE)", "quiet >= off"):
            self.assertIn(token, metrics)
        self.assertIn("matched = mem[key] > 0", self.engine)
        self.assertIn("cal_active >= 0 && matched", self.engine)

    def test_rise_references_onset_not_midi_on(self):
        metrics = self.engine.split("function cal_metric(", 1)[1].split("function cal_batch_metric", 1)[0]
        self.assertIn("first = cal_snap_field(k, 24)", metrics)
        self.assertIn("(first - onset) * 1000", metrics)
        self.assertNotIn("(peak - on)", metrics)
        self.assertIn("(g_cal_last_t - onset) * 1000", metrics)

    def test_batch_has_per_metric_finality_and_verified_baseline(self):
        batch = self.engine.split("function cal_batch_metric(", 1)[1]
        self.assertIn("cal_snap_field(k, 11) > 0", batch)
        self.assertIn("CAL_BAD | CAL_BASELINE_UNVERIFIED", batch)
        self.assertIn("metric != 2 || ((flags & CAL_QUIET)", batch)
        self.assertIn("value = cal_metric(k, metric)", batch)
        self.assertNotIn("g_cal_selected", batch)

    def test_phrase_members_keep_first_on_and_last_matched_off(self):
        join = self.engine.split("function cal_join_phrase(", 1)[1].split("function cal_event(", 1)[0]
        self.assertIn("cal_put(k, 20, cal_field(k, 20) + 1)", join)
        self.assertIn("cal_put(k, 4, -1); cal_put(k, 7, -1)", join)
        self.assertNotIn("cal_put(k, 3,", join)
        self.assertNotIn("cal_put(k, 6,", join)
        self.assertIn("cal_mode ? cal_notes_down == 0", self.engine)
        self.assertIn("cal_clock - cal_latest_clock >= 5 * srate ? cal_finish(8)", self.engine)

    def test_native_probe_embeds_real_engine_without_implicit_substitutions(self):
        probe = build()
        self.assertIn("function cal_sample(", probe)
        self.assertIn("function cal_batch_metric(", probe)
        self.assertIn("probe_scene_index >= 27", probe)
        self.assertIn("gmem[0] = 9719", probe)
        self.assertIn("cal_sample(amp, -amp)", probe)
        self.assertIn("scene == 16 ? 96000", probe)
        self.assertNotRegex(probe, r"\bsrate\b|\bplay_state\b|\bsamplesblock\b")
        self.assertEqual(probe.count("\n@init\n"), 1)
        self.assertNotIn("import bloomscope", probe)

    def test_probe_separates_gesture_membership_from_raw_lead_in_eligibility(self):
        probe = build()
        for token in (
            "function probe_lead_in_regressions()", "loop(5,",
            "kind==2 ? 1 : 50", "pulse=kind==3 ? 7520 : 7840",
            "kind==4 ? 0.0005 : 0.002", "g_cal_count==2&&cal_snap_field(1,20)==4",
            "cal_snap_field(1,13)==(expected ? 1 : 0)",
            "lead==159&&cal_baseline_samples==400", "lead>=400",
            "(cal_batch_metric(1,0)<0)==expected",
        ):
            self.assertIn(token, probe)
        # The reduced fixture changes the signal/Quiet confirmation, never the
        # production baseline constant or the actual cal_event implementation.
        self.assertIn("CAL_BASELINE_MS = 50", probe)
        self.assertIn("verified = cal_prequiet >= cal_baseline_samples", probe)
        reduced = probe.split("function probe_lead_in_regressions()", 1)[1]
        self.assertNotRegex(reduced, r"\bcal_baseline_samples\s*=(?!=)")

    def test_probe_exercises_rebound_without_new_note_and_setting_timeouts(self):
        probe = build()
        self.assertIn("function probe_extra_scene(kind)", probe)
        self.assertIn("kind == 1 ? 5.5 : kind == 2 ? 30.6", probe)
        self.assertIn("cal_snap_field(0, 12) == (kind == 1 ? 8 : 7)", probe)
        self.assertIn("slider14 == old_quiet && cal_db == old_quiet", probe)
        self.assertIn("scene == 19 ? 33 : scene == 20 ? 257", probe)

    def test_probe_covers_ripple_plateau_rerise_late_maximum_and_partial_trials(self):
        probe = build()
        for token in ("sin(2 * $pi * 1000 * t)", "cal_snap_field(0, 28) == 2",
                      "cal_snap_field(0, 28) == 1", "cal_snap_field(0, 24) >= 0.22",
                      "cal_snap_field(0, 6) >= 0.65", "CAL_BASELINE_UNVERIFIED",
                      "cal_batch_metric(0, 1) >= 0", "CAL_AUDIO_EXCURSION",
                      "cal_snap_field(0, 12) == 9", "cal_snap_field(0, 10) & CAL_EPISODES"):
            self.assertIn(token, probe)


if __name__ == "__main__":
    unittest.main(verbosity=2)
