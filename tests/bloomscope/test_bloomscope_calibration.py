"""Calibration architecture/source contracts and deterministic probe generation."""
from pathlib import Path
import re
import unittest

from build_calibration_host_probe import build
from build_timing_host_probe import build as build_timing

SRC = Path(__file__).resolve().parents[2] / "bloomscope"


class CalibrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main = (SRC / "bloomscope.jsfx").read_text()
        cls.engine = (SRC / "bloomscope_calibration.jsfx-inc").read_text()
        cls.timing = (SRC / "bloomscope_timing.jsfx-inc").read_text()
        cls.context = (SRC / "bloomscope_track_context.lua").read_text()

    def test_fixed_disjoint_storage_precedes_audio_ring(self):
        capacity, fields, queue = 512, 24, 4096
        spans = [(0, capacity * fields), (capacity * fields, 2 * capacity * fields)]
        base = spans[-1][1]
        spans.append((base, base + queue * 4))
        base = spans[-1][1]
        spans.extend(((base, base + 2048), (base + 2048, base + 4096), (base + 4096, base + 4112)))
        self.assertTrue(all(a[1] <= b[0] for a, b in zip(spans, spans[1:])))
        base = spans[-1][1]
        spans.extend(((base, base + capacity), (base + capacity, base + capacity + 4096)))
        self.assertEqual(spans[-1][1], 49680)
        self.assertIn("MEM_CAL_VISIBLE = MEM_CAL_STATS + 16", self.engine)
        self.assertIn("MEM_CAL_END = MEM_CAL_NOTE_TRIAL + MIDI_CAPACITY", self.engine)
        self.assertIn("cal_init(MEM_MIDI_END)", self.main)
        self.assertIn("MEM_CAPTURE_BASE = MEM_CAL_END", self.main)
        self.assertIn("CAL_CAPACITY = 512", self.engine)
        self.assertIn("CAL_QUEUE = 4096", self.engine)

    def test_audio_writer_and_gui_snapshot_publication(self):
        self.assertIn("atomic_add(cal_revision, 1)", self.engine)
        self.assertIn("rev % 2 == 0", self.engine)
        self.assertIn("rev == atomic_get(cal_revision)", self.engine)
        self.assertIn("cal_s >= samplesblock", self.engine)
        self.assertIn("memcpy(MEM_CAL_SNAP, MEM_CAL_TRIAL", self.engine)
        self.assertIn("summary = cal_summary_rev", self.engine)
        self.assertIn("g_cal_summary_rev = summary", self.engine)
        self.assertIn("cal_frame_ok = snapshot_calibration()", self.main)
        self.assertNotIn("cal_put(", self.timing)
        self.assertNotIn("file_open(", self.engine)

    def test_queued_midi_preserves_output_before_analysis(self):
        self.assertLess(self.main.index("midisend(midi_offset"), self.main.index("cal_queue_event(midi_offset"))
        self.assertIn("midi_bus == 0 ? cal_queue_event", self.main)
        self.assertIn("mem[MEM_CAL_QUEUE + cal_queue_pos * 4] <= cal_s", self.engine)
        self.assertIn("type == 144 && velocity > 0", self.engine)
        self.assertNotIn("midisend(", self.engine)
        self.assertNotIn("midirecv(", self.engine)
        self.assertNotRegex(self.main, r"(?m)^\s*spl[01]\s*=")

    def test_completed_quiet_response_is_finalized_before_next_on(self):
        event = self.engine.split("function cal_event(", 1)[1].split("function cal_sample(", 1)[0]
        self.assertIn("(flags & CAL_OFF) && (flags & CAL_QUIET) && !cal_waiting_latest ? cal_complete()", event)
        self.assertLess(event.index("cal_complete()"), event.index("mem[key] += 1"))
        self.assertIn("function cal_complete()", self.engine)
        self.assertIn("probe_scene(7)", build())

    def test_invalid_analysis_midi_offsets_fail_closed_until_reset(self):
        self.assertIn("offset >= 0 && offset < samplesblock", self.engine)
        self.assertIn("offset >= mem[MEM_CAL_QUEUE + (cal_queue_n - 1) * 4]", self.engine)
        self.assertIn("cal_skipped += 1; cal_queue_lost = 1", self.engine)
        self.assertIn("isolated = !cal_queue_lost", self.engine)
        self.assertIn("cal_skipped = 0; cal_queue_lost = 0", self.engine)
        self.assertIn("probe_scene(6)", build())

    def test_a_gesture_closes_at_a_midi_rest(self):
        """A long release tail must not merge every following note into one trial."""
        self.assertIn("cal_last_off_clock = -1;   // clock at the last released key", self.engine)
        self.assertIn("cal_last_off_clock = cal_clock;", self.engine)
        self.assertIn("cal_mode && cal_active >= 0 && cal_notes_down == 0 && cal_last_off_clock >= 0 &&",
                      self.engine)
        self.assertIn("cal_clock - cal_last_off_clock >= cal_quiet_samples ? cal_finish(9);", self.engine)
        # The rest is checked before the new note joins, and only in Gesture mode.
        event = self.engine.split("cal_clock - cal_last_off_clock >= cal_quiet_samples ? cal_finish(9);", 1)[1]
        self.assertIn("cal_mode && cal_active >= 0 ? cal_join_phrase(t, amp)", event)
        self.assertIn('"Gesture closed at a rest"', self.timing)
        self.assertIn("span and tail need a quiet end", self.timing)

    def test_a_capture_that_could_not_observe_quiet_still_accepts_the_first_note(self):
        """Missing evidence is not evidence of sound: only the first hops."""
        self.assertIn("cal_notes_down == 0 &&", self.engine)
        self.assertIn("(cal_prequiet >= cal_quiet_samples || cap_n * CAP_HOP < cal_quiet_samples)",
                      self.engine)
        # The exemption is bounded by the capture, not by the calibration epoch.
        self.assertNotIn("cal_clock < cal_quiet_samples", self.engine)

    def test_raw_linked_samples_and_strict_quiet_baseline(self):
        self.assertIn("amp = max(abs(l), abs(r))", self.engine)
        self.assertIn("cal_prequiet >= cal_quiet_samples", self.engine)
        self.assertIn("cal_below >= cal_quiet_samples", self.engine)
        self.assertIn("cal_put(k, 7, cal_below_t)", self.engine)
        self.assertIn("CAL_EPISODES", self.engine)
        self.assertIn("cal_finish(6)", self.engine)

    def test_appended_parameters_and_independent_reset(self):
        for name in ("MIDI-to-audio timing", "Calibration threshold (dBFS)",
                     "Peak search window (ms)", "Quiet confirmation (ms)",
                     "Reset calibration", "Track context token", "Calibration unit"):
            self.assertIn(name, self.main)
        reset = self.engine.split("function cal_reset_data()", 1)[1].split("function cal_init", 1)[0]
        self.assertNotIn("capture_reset(", reset)
        self.assertNotIn("midi_reset(", reset)
        self.assertNotIn("slider2", reset)
        self.assertIn("changed || slider17", self.engine)

    def test_no_zero_tail_for_early_quiet_or_delayed_onset(self):
        metrics = self.engine.split("function cal_metric(", 1)[1]
        self.assertIn("flags & CAL_OFF_SOUND", metrics)
        event = self.engine.split("function cal_event(", 1)[1].split("function cal_sample(", 1)[0]
        self.assertIn("(flags & CAL_SEEN) && !(flags & CAL_QUIET) && !cal_waiting_latest ? flags |= CAL_OFF_SOUND", event)
        self.assertNotIn("amp >= cal_threshold", event)
        self.assertIn("!(flags & CAL_LATE)", metrics)
        self.assertIn("quiet >= off", metrics)
        self.assertIn("flags & CAL_BAD ? -1", metrics)
        self.assertIn("Audio ended before key release", self.timing)
        self.assertIn("Audio began after note-off", self.timing)
        self.assertIn("No eligible post-release response", self.timing)

    def test_statistics_are_per_metric_and_selection_independent(self):
        stats = self.timing.split("function cal_statistics()", 1)[1].split("function cal_note_matches", 1)[0]
        self.assertIn("value = cal_metric(k, m)", stats)
        self.assertIn("value >= 0", stats)
        self.assertIn("g_cal_summary_rev", stats)
        self.assertNotIn("g_cal_selected", stats)
        self.assertIn("mem[base + mid - 1]", stats)
        self.assertIn("g_cal_pinned = 1", self.timing)
        self.assertIn("g_cal_seen_epoch != g_cal_epoch", self.timing)

    def test_timing_is_defined_after_its_control_bar_dependencies(self):
        self.assertLess(self.main.index("import bloomscope_controlbar.jsfx-inc"),
                        self.main.index("import bloomscope_timing.jsfx-inc"))
        self.assertLess(self.main.index("import bloomscope_timing.jsfx-inc"),
                        self.main.index("import bloomscope_help.jsfx-inc"))
        self.assertLess(self.main.index("cbm_draw();"), self.main.index("draw_timing_row(cal_frame_ok)"))
        self.assertLess(self.main.index("draw_timing_row(cal_frame_ok)"), self.main.index("cbm_draw_menu();"))

    def test_track_helper_does_not_infer_patch_or_change_audio(self):
        self.assertIn("reaper.GetTrackName(track)", self.context)
        self.assertIn("Track context token", self.context)
        self.assertIn("local BASE, SLOTS, STRIDE = 65536, 64, 320", self.context)
        self.assertIn("utf8.len(name)", self.context)
        self.assertIn("gmem[b + 5] == context_nonce", self.timing)
        self.assertIn("age < 2", self.timing)
        for forbidden in ("TrackFX_SetPreset", "SetMediaTrackInfo_Value", "MIDI_Insert", "dofile("):
            self.assertNotIn(forbidden, self.context)
        self.assertIn("[script main=main] bloomscope_track_context.lua", self.main)

    def test_timing_discloses_pending_reset_and_configuration_changes(self):
        self.assertIn("ready && !slider17", self.timing)
        self.assertIn("Reset pending next audio block", self.timing)
        self.assertIn("New settings pending next audio block", self.timing)
        self.assertIn("g_cal_count > 0 ? g_cal_db : slider14", self.timing)

    def test_selection_and_markers_require_matching_capture_segment(self):
        self.assertIn("cal_put(k, 19, midi_segment_id)", self.engine)
        self.assertIn("cal_snap_field(row, 19) == note_field(note, 6)", self.timing)
        self.assertIn("mem[MEM_MIDI_VISIBLE + note] ? row = cal_find_note(note)", self.timing)
        self.assertIn("mem[MEM_CAL_VISIBLE + row] = 1", self.timing)
        self.assertIn("mem[MEM_CAL_VISIBLE + k] ? (", self.timing)

    def test_phrase_grouping_keeps_first_on_and_last_matched_off(self):
        join = self.engine.split("function cal_join_phrase(", 1)[1].split("function cal_event(", 1)[0]
        event = self.engine.split("function cal_event(", 1)[1].split("function cal_sample(", 1)[0]
        self.assertIn("cal_mode && cal_active >= 0 ? cal_join_phrase", event)
        self.assertIn("cal_mode ? cal_notes_down == 0", event)
        self.assertIn("cal_active >= 0 && matched", event)
        self.assertIn("cal_put(k, 20, cal_field(k, 20) + 1)", join)
        self.assertIn("cal_put(k, 21, t)", join)
        self.assertIn("cal_put(k, 4, -1); cal_put(k, 7, -1)", join)
        self.assertNotIn("cal_put(k, 3,", join)
        self.assertNotIn("cal_on_clock =", join)
        self.assertNotIn("cal_put(k, 6,", join)

    def test_phrase_completion_waits_for_latest_response_and_final_quiet(self):
        sample = self.engine.split("function cal_sample(", 1)[1].split("function snapshot_calibration", 1)[0]
        self.assertIn("cal_mode && cal_waiting_latest && amp >= cal_threshold", sample)
        self.assertIn("(flags & CAL_QUIET) && (flags & CAL_OFF) && !cal_waiting_latest ? cal_complete()", sample)
        self.assertIn("cal_clock - cal_latest_clock >= 5 * srate ? cal_finish(8)", sample)
        # Quiet must still be detected while awaiting a newly joined note's response.
        self.assertIn("flags & CAL_SEEN ? (\n          amp < cal_threshold", sample)
        self.assertIn("flags = (flags | CAL_EPISODES) & (65535 - CAL_QUIET)", sample)
        self.assertIn("(flags & CAL_EPISODES) && !cal_mode ? cal_finish(6)", sample)
        metrics = self.engine.split("function cal_metric(", 1)[1]
        self.assertEqual(metrics.count("cal_snap_field(k, 11) == 1"), 2)
        self.assertIn("slider19 != cal_mode", self.engine)

    def test_gesture_selection_uses_note_on_range_and_segment(self):
        match = self.timing.split("function cal_note_matches", 1)[1].split("function timing_mouse", 1)[0]
        self.assertIn("note_field(note, 7)", match)
        self.assertIn("cal_snap_field(row, 22) == 1", match)
        self.assertIn("note_field(note, 0) >= cal_snap_field(row, 3) - eps", match)
        self.assertIn("note_field(note, 0) <= cal_snap_field(row, 21) + eps", match)
        self.assertIn("Early peak", self.timing)
        self.assertIn("Final tail", self.timing)
        self.assertIn("g_cal_mode = cal_mode", self.engine)
        self.assertIn("kind == 1 ? 1 : 2", self.timing)

    def test_timing_status_row_reclaims_width_at_a_fixed_readable_font(self):
        layout = (SRC / "bloomscope_layout.jsfx-inc").read_text()
        self.assertIn("g_content_right = gfx_w", layout)
        self.assertIn("TIMING_STATUS_HEIGHT = 26", layout)
        self.assertIn("(slider13 ? TIMING_STATUS_HEIGHT : 0)", layout)
        self.assertNotIn("g_timing_visible", layout)
        self.assertNotIn("INSPECTOR_WIDTH", self.timing)
        self.assertIn("CAL_ROW_FONT = STATUS_FONT", self.timing)
        self.assertIn("x + w <= right", self.timing)
        self.assertIn("g_cal_row_overflow", self.timing)
        self.assertIn('"+more"', self.timing)
        self.assertNotIn("timing_row_field(7,", self.timing)
        self.assertNotIn("g_cal_details_x", self.timing)
        self.assertIn("right = gfx_w - PLOT_RIGHT", self.timing)
        help_text = (SRC / "bloomscope_help.jsfx-inc").read_text()
        self.assertIn(">Calibration unit|%sNote|<%sPhrase / Gesture", help_text)
        self.assertIn("slider19 = choice - 8", help_text)

    def test_a_pin_is_released_when_its_response_leaves_the_view(self):
        """A pin is a subject, not a latch: out of view, the view follows again."""
        pin = self.timing.split("g_cal_pinned ? (", 1)[1].split("// Keep the hovered response stable", 1)[0]
        self.assertIn("stuck = max(0, min(g_cal_selected, CAL_CAPACITY - 1))", pin)
        self.assertIn("!mem[MEM_CAL_VISIBLE + stuck] ? ( g_cal_pinned = 0; g_cal_selected = latest; )", pin)
        # Placement: only where the visibility flags were just computed, never on
        # a dropped frame or with the timing row off (the flags are zeroed then).
        visibility = self.timing.index("latest = max(latest, row);")
        self.assertLess(visibility, self.timing.index("g_cal_pinned ? ("))
        self.assertLess(self.timing.index("g_cal_pinned ? ("),
                        self.timing.index("!g_cal_details && !g_cal_modal_block ? (", visibility))
        # The click that chooses a subject also releases it, over empty plot.
        click = self.timing.split("left && !timing_prev_left && cbm_open() == 0 ? (", 1)[1].split("timing_prev_left = left", 1)[0]
        self.assertIn("ready && g_cal_hover >= 0 ? ( g_cal_selected = g_cal_hover; g_cal_pinned = 1; )", click)
        self.assertIn("g_cal_pinned = 0; g_cal_selected = latest;", click)
        self.assertIn("mouse_x >= g_plot_x && mouse_x <= g_plot_x + g_plot_w", click)
        self.assertIn("mouse_y >= g_plot_y && mouse_y <= g_plot_y + g_plot_h", click)

    def test_medians_include_the_running_response_without_per_frame_sorts(self):
        """The live value moves the median, but the sort stays throttled."""
        metrics = self.engine.split("function cal_metric(", 1)[1]
        self.assertIn("k == g_cal_active_trial && (flags & CAL_SEEN) && g_cal_elapsed_ms >= 0", metrics)
        # A completed trial still reports its quiet-derived duration first.
        self.assertLess(metrics.index("(flags & CAL_QUIET) && (cal_snap_field(k, 22) == 0"),
                        metrics.index("k == g_cal_active_trial"))
        snapshot = self.engine.split("function snapshot_calibration()", 1)[1].split("// Metric index", 1)[0]
        self.assertIn("g_cal_active_trial = cal_active", snapshot)
        self.assertIn("(cal_clock - cal_on_clock) * 1000 / max(srate, 1) : -1", snapshot)
        self.assertLess(snapshot.index("g_cal_active_trial = cal_active"),
                        snapshot.index("rev == atomic_get(cal_revision)"))
        stats = self.timing.split("function cal_statistics()", 1)[1].split("function cal_note_matches", 1)[0]
        self.assertIn("CAL_LIVE_STEP", stats)
        self.assertIn("CAL_LIVE_PERIOD", stats)
        self.assertIn("g_cal_stats_rev != g_cal_summary_rev || live", stats)
        self.assertIn("CAL_LIVE_STEP = 25", self.timing)
        self.assertIn("CAL_LIVE_PERIOD = 0.25", self.timing)

    def test_automatic_landmarks_and_optional_pin_have_no_selected_only_gate(self):
        draw = self.timing.split("function draw_calibration_markers", 1)[1].split("function timing_hover_content", 1)[0]
        self.assertIn("loop(g_cal_count", draw)
        self.assertIn("mem[MEM_CAL_VISIBLE + k] ? (", draw)
        self.assertIn("ready && slider13 && g_panels_fit", draw)
        self.assertNotIn("g_timing_visible", draw)
        self.assertIn("!g_cal_pinned && !g_cal_details", self.timing)
        self.assertIn("g_cal_selected = g_cal_hover >= 0 ? g_cal_hover : latest", self.timing)
        self.assertIn("while (lo <= hi)", self.timing)
        self.assertIn("cal_note_matches(row, note)", self.timing)
        self.assertIn("mem[MEM_CAL_NOTE_TRIAL + note] == g_cal_selected", draw)

    def test_unavailable_timing_explains_cause_without_four_na_values(self):
        self.assertIn("No confirmed quiet before the first note", self.timing)
        self.assertIn("Another note was still active", self.timing)
        self.assertIn("MIDI analysis lost some events", self.timing)
        self.assertIn("Other gestures can still have valid values", self.timing)
        self.assertIn("cal_put(k, 13, isolated ? 0 : cal_queue_lost ? 3", self.engine)
        self.assertIn("ready ? cal_statistics()", self.timing)
        self.assertNotIn("Batch & detection", self.timing)
        self.assertNotIn("g_cal_popup_tab", self.timing)
        self.assertNotIn('"%s: N/A"', self.timing)

    def test_details_popup_is_modal_dismissible_and_scrollable(self):
        self.assertIn("function draw_timing_popup", self.timing)
        self.assertIn("g_cal_details && key == 27 ? timing_popup_close()", self.timing)
        self.assertIn("!inside ||", self.timing)
        self.assertIn("g_cal_popup_scroll - wd / 120 * 40", self.timing)
        self.assertIn("y >= g_cal_popup_body && y + size + 3 <= g_cal_popup_bottom", self.timing)
        guard = self.main.split("function ctl_mouse_guarded()", 1)[1].split("function ctl_draw_menu_items", 1)[0]
        self.assertIn("g_cal_details || g_cal_modal_block", guard)
        for name in ("CBM_WHEEL", "CBM_DOWN", "CBM_RDOWN"):
            self.assertIn(name, guard)
        self.assertLess(self.main.index("draw_context_help(frame_ok"), self.main.index("draw_timing_popup(cal_frame_ok)"))

    def test_native_ui_fixture_embeds_real_sources_without_audio_callbacks(self):
        source = build_timing()
        self.assertIn("function timing_mouse", source)
        self.assertIn("function cal_find_note", source)
        self.assertIn("function timing_hover_content", source)
        self.assertIn("cal_find_note(1) == 1", source)
        self.assertIn("g_cal_marker == 1 && g_cal_marker_kind == 0", source)
        self.assertIn("gmem[0] = 9226", source)
        self.assertIn("ui_assert(g_cal_details == 1)", source)
        self.assertNotIn("\n@block\n", source)
        self.assertNotIn("\n@sample\n", source)
        self.assertEqual(source.count("\n@init\n"), 1)
        self.assertNotIn("import bloomscope", source)

    def test_actual_source_probe_has_only_explicit_host_substitutions(self):
        probe = build()
        self.assertIn("options:gmem=BloomScope_Calibration_Probe_v1", probe)
        self.assertIn("function cal_sample(", probe)
        self.assertIn("probe_scene(0); probe_scene(1); probe_scene(2); probe_scene(3); probe_scene(4)", probe)
        self.assertIn("gmem[0] = 9166", probe)
        self.assertIn("function cal_statistics()", probe)
        self.assertIn("probe_scene(5)", probe)
        self.assertIn("mem[MEM_CAL_STATS + 1] - 25", probe)
        self.assertIn("amp, -amp", probe)
        self.assertIn("start + i == 7680", probe)
        self.assertIn("start + i == 19200", probe)
        for scene in range(5):
            self.assertIn(f"probe_phrase({scene})", probe)
        self.assertIn("cal_snap_field(0, 20)", probe)
        self.assertIn("cal_snap_field(0, 12) == 8", probe)
        self.assertIn("cal_count == 0 && cal_mode == 0", probe)
        self.assertNotRegex(probe, r"\bsrate\b")
        self.assertNotRegex(probe, r"\bplay_state\b")


if __name__ == "__main__":
    unittest.main(verbosity=2)
