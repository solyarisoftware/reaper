"""Frozen P4/D1 selection and presentation contracts; no native graphics claim."""
from dataclasses import dataclass
from pathlib import Path
import math
import re
import unittest

SRC = Path(__file__).resolve().parents[2] / "bloomscope"


def body(source, name):
    return source.split(f"function {name}(", 1)[1].split("\nfunction ", 1)[0]


def observation_visible(on, end, now, window, segment, segments):
    """GUI ownership model: an observed tail, not just visible MIDI gates."""
    own = [s for s in segments if s[0] == segment]
    if not own:
        return False
    a = max(on, now - window, own[0][1])
    b = min(end, now, own[0][2])
    while a <= b:
        covering = [s[2] for s in segments if s[0] > segment and s[1] <= a <= s[2]]
        if not covering:
            return True
        a = max(covering) + 1 / 48000
    return False


def bracket(start, end, now, window, x, width):
    if end < start or start > now or end < now - window:
        return None
    a = x + width - (now - start) * width / window
    b = x + width - (now - end) * width / window
    return max(x, min(x + width, a)), max(x, min(x + width, b)), a < x, b > x + width


def summary_cells(width):
    label = 94 if width < 640 else 112
    return label, (width - 24 - label) / 2


@dataclass
class Modal:
    selected: int = 1
    details: bool = False
    subject: int = -1
    blocked: bool = False
    release_armed: bool = False
    prev_left: bool = False
    prev_wheel: int = 0

    def guard(self, left=False, wheel=0):
        if self.blocked:
            if not left and wheel == self.prev_wheel:
                if self.release_armed:
                    self.blocked = False
                else:
                    self.release_armed = True
            else:
                self.release_armed = False

    def close(self):
        self.details = False
        self.subject = -1
        self.blocked = True
        self.release_armed = False

    def frame(self, *, left=False, wheel=0, ready=True, open_button=False, outside=False,
              epoch_reset=False, latest=2):
        if epoch_reset:
            if self.details:
                self.close()
            self.selected = -1
        elif self.details:
            self.selected = self.subject
        elif ready and not self.blocked:
            self.selected = latest
        if left and not self.prev_left:
            if self.details and outside:
                self.close()
            elif ready and not self.blocked and open_button:
                self.details = True
                self.subject = self.selected
        self.prev_left = left
        self.prev_wheel = wheel


class SelectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main = (SRC / "bloomscope.jsfx").read_text()
        cls.plot = (SRC / "bloomscope_plot.jsfx-inc").read_text()
        cls.timing = (SRC / "bloomscope_timing.jsfx-inc").read_text()
        cls.notes = (SRC / "bloomscope_notes.jsfx-inc").read_text()
        cls.layout = (SRC / "bloomscope_layout.jsfx-inc").read_text()

    def test_guide_and_arrow_keep_the_same_fractional_raster_column(self):
        self.assertIn("x = floor(x + 0.5)", body(self.notes, "draw_guide_line"))
        self.assertIn("cx = floor(x + 0.5)", body(self.notes, "draw_note_arrow"))
        self.assertEqual(math.floor(1337.6 + 0.5), 1338)

    def test_tail_visibility_survives_offscreen_gates_and_partial_interruption(self):
        segs = [(1, 0, 20)]
        self.assertTrue(observation_visible(0, 12, 14, 5, 1, segs))
        self.assertFalse(observation_visible(0, 8, 14, 5, 1, segs))
        end = body(self.timing, "cal_response_end")
        self.assertIn("g_cal_last_t", end)
        self.assertIn("cal_snap_field(k, 29)", end)
        self.assertNotIn("cal_snap_field(k, 21)", end)
        self.assertIn("cal_response_visible(k)", body(self.timing, "timing_mouse"))

    def test_newer_loop_ownership_hides_old_audio_not_uncovered_tail(self):
        self.assertFalse(observation_visible(0, 12, 14, 5, 1, [(1, 0, 20), (2, 8, 15)]))
        self.assertTrue(observation_visible(0, 12, 14, 5, 1, [(1, 0, 20), (2, 10, 11)]))
        self.assertFalse(observation_visible(0, 12, 14, 5, 1, [(2, 0, 20)]))
        self.assertIn("note_segment_published(s)", body(self.timing, "cal_response_visible"))
        self.assertIn("cal_response_time_visible(k, t)", body(self.timing, "timing_mouse"))

    def test_hover_retention_releases_outside_inspection_on_accepted_frame(self):
        mouse = body(self.timing, "timing_mouse")
        self.assertIn("!g_cal_details && g_cal_selected >= 0", mouse)
        self.assertIn("!mem[MEM_CAL_VISIBLE + g_cal_selected]", mouse)
        self.assertIn("frame_ready && slider13", mouse)
        self.assertIn("mouse_y < g_cal_row_y + RESPONSE_PANEL_HEIGHT", mouse)
        self.assertNotIn("g_cal_pinned", self.timing)
        self.assertNotIn("g_cal_row_hover == 7", mouse)

    def test_response_click_opens_snapshot_and_locks_offscreen_subject(self):
        modal = Modal()
        modal.frame(left=True, open_button=True, latest=7)
        self.assertEqual(modal.subject, 7)
        modal.frame(latest=9)
        self.assertEqual(modal.selected, 7)
        mouse = body(self.timing, "timing_mouse")
        self.assertIn("g_cal_hover>=0 ? inspection_open(g_cal_hover)", mouse)
        opening = body(self.timing, "inspection_open")
        self.assertIn("g_cal_selected=k", opening)
        self.assertIn("g_inspection_valid=1", opening)
        self.assertNotIn("g_cal_details = 1", opening)
        self.assertIn("g_inspection_valid ? inspection_close()", mouse)
        self.assertNotIn('"Details"', body(self.timing, "timing_row_text"))

    def test_modal_epoch_reset_closes_instead_of_silently_retargeting(self):
        modal = Modal()
        modal.frame(left=True, open_button=True)
        modal.frame(epoch_reset=True)
        self.assertFalse(modal.details)
        self.assertEqual(modal.selected, -1)
        self.assertTrue(modal.blocked)
        self.assertIn("g_inspection_valid ? inspection_close()", body(self.timing, "timing_mouse"))
        self.assertNotIn("g_inspection_valid=0", body(self.timing, "timing_popup_close"))

    def test_close_and_esc_consume_click_wheel_without_replay(self):
        modal = Modal()
        modal.frame(left=True, open_button=True)
        modal.frame()
        modal.frame(left=True, outside=True, wheel=120)
        modal.guard(left=True, wheel=120)
        self.assertTrue(modal.blocked)
        modal.frame(left=True, open_button=True, wheel=120)
        self.assertFalse(modal.details)
        modal.guard(wheel=120)
        modal.frame(wheel=120)
        modal.guard(wheel=120)
        self.assertFalse(modal.blocked)
        modal.close()  # Esc with a fresh wheel delta, even with no button down
        modal.guard(wheel=240)
        self.assertTrue(modal.blocked)
        modal.frame(wheel=240)
        self.assertIn("mouse_wheel == timing_prev_wheel", body(self.timing, "timing_input_guard"))
        self.assertIn("timing_prev_wheel = mouse_wheel", body(self.timing, "timing_mouse"))
        self.assertIn("key == 27", body(self.timing, "timing_popup_key"))

    def test_rejected_frame_consumes_open_edge_without_stale_selection(self):
        modal = Modal()
        modal.frame(left=True, ready=False, open_button=True)
        modal.frame(left=True, ready=True, open_button=True)
        self.assertFalse(modal.details)
        self.assertIn("!g_cal_modal_block && ready && frame_ready", body(self.timing, "timing_mouse"))
        self.assertIn("timing_prev_left = left", body(self.timing, "timing_mouse"))

    def test_timing_strip_has_midi_above_audio_without_result_table(self):
        row = body(self.timing, "timing_row_layout")
        for label in ('"MIDI"','"AUDIO"','"Onset latency"','"Release time"'):
            self.assertIn(label,row)
        self.assertIn("g_cal_row_y+9,1,flags&CAL_OFF",row)
        self.assertIn("g_cal_row_y+32",row)
        self.assertIn("g_cal_row_y+54",row)
        self.assertNotIn('"Response"',row)
        self.assertNotIn('"Batch median"',row)
        self.assertIn("TIMING_STRIP_HEIGHT = 72",self.layout)
        self.assertIn("g_status_y = gfx_h - STATUS_TEXT_MARGIN + 4",self.layout)

    def test_brackets_are_proportional_clipped_and_do_not_fake_duration(self):
        self.assertEqual(bracket(2, 4, 5, 5, 46, 300), (166, 286, False, False))
        self.assertEqual(bracket(-1, 4, 5, 5, 46, 300), (46, 286, True, False))
        self.assertEqual(bracket(4, 4, 5, 5, 46, 300), (286, 286, False, False))
        self.assertIsNone(bracket(4, 3, 5, 5, 46, 300))
        lane = body(self.timing, "timing_segment")
        self.assertIn("ev_x_of_time(start", lane)
        self.assertIn("ev_x_of_time(finish", lane)
        self.assertIn("a>=left ?", lane)
        self.assertIn("closed && b<=right ?", lane)
        self.assertIn("midi ? palette_midi(1) : palette_landmarks",lane)
        self.assertNotIn("max(1, x2 - x1)", lane)

    def test_statistics_use_finalized_batch_api_never_live_durations(self):
        stats = body(self.timing, "cal_statistics")
        self.assertIn("value = cal_batch_metric(k, m)", stats)
        self.assertNotIn("cal_metric(k, m)", stats)
        self.assertIn("CAL_BAD | CAL_BASELINE_UNVERIFIED", stats)
        self.assertIn("g_cal_summary_rev", stats)
        self.assertIn("n % 2 ? mem[base + mid]", stats)
        self.assertIn("mem[MEM_CAL_STATS + m * 4 + 1] = -1", stats)
        self.assertNotIn("CAL_LIVE_STEP", self.timing)

    def test_independent_metric_cache_counts_medians_and_empty_batch(self):
        # Inputs are finalized eligible API results, not an engine detector model.
        rows = [(10, 100, 1000, 500), (20, -1, -1, 600), (30, 300, -1, -1)]
        def cache(rows):
            result = []
            for m in range(4):
                values = sorted(row[m] for row in rows if row[m] >= 0)
                n = len(values)
                mid = n // 2
                median = -1 if not n else values[mid] if n % 2 else (values[mid-1] + values[mid]) / 2
                result.append((n, median))
            return result
        self.assertEqual(cache(rows), [(3, 20), (2, 200), (1, 1000), (2, 550)])
        self.assertEqual(cache([]), [(0, -1)] * 4)
        self.assertEqual(cache(list(reversed(rows))), cache(rows))
        # Selection order cannot affect cache scope or recomputation.
        self.assertNotIn("g_cal_selected", body(self.timing, "cal_statistics"))

    def test_selected_full_labels_unselected_shapes_and_actual_coincidence(self):
        markers = body(self.timing, "draw_calibration_markers")
        self.assertIn("selected=k==g_cal_selected",markers)
        legend=body(self.timing,"draw_landmark_legend")
        self.assertIn("cal_snap_field(k,24)==cal_snap_field(k,6)",legend)
        self.assertIn("!(i==2&&coincident)",legend)
        self.assertIn("timing_marker_shape", markers)
        names=body(self.layout,"landmark_legend_text")
        for label in ('"First / Max peak"','"Onset"','"First peak"','"Max peak"','"Quiet"'):
            self.assertIn(label,names)
        self.assertIn("gfx_triangle", body(self.timing, "timing_marker_shape"))
        self.assertIn("gfx_circle", body(self.timing, "timing_marker_shape"))
        self.assertIn("gfx_rect", body(self.timing, "timing_marker_shape"))
        self.assertIn("palette_landmarks", markers)
        self.assertNotIn("timing_reference_label(",markers)
        self.assertNotIn("gfx_drawstr(",markers)
        self.assertNotIn("gfx_rect(",markers)

    def test_max_first_fields_independent_quiet_offscale_not_clamped_symbol(self):
        landmark = body(self.timing, "cal_landmark")
        self.assertIn("kind == 1 ? 24", landmark)
        self.assertIn("kind == 1 ? 25", landmark)
        self.assertIn("kind == 1 ? 26 + panel", landmark)
        self.assertIn("CAL_FIRST_DONE", landmark)
        self.assertIn("kind != 3 || g_cal_db >= slider3", landmark)
        self.assertIn("below Floor",body(self.layout,"landmark_legend_text"))
        self.assertIn("g_cal_db>=slider3 ?",body(self.timing,"draw_calibration_markers"))

    def test_fill_observed_end_blue_gradient_and_original_lr_contours(self):
        fill = body(self.timing, "prepare_response_fill")
        self.assertIn("start = cal_snap_field(k, 5)", fill)
        self.assertIn("finish = cal_response_end(k)", fill)
        selected_fill=body(self.plot,"fill_audio_column")
        self.assertIn("palette_midi(0.28)",selected_fill)
        self.assertNotIn("palette_landmarks(",selected_fill)
        self.assertIn("x >= g_response_fill_left && x <= g_response_fill_right", self.plot)
        self.assertIn("plot_response_column_owned(x)", body(self.plot, "fill_audio_column"))
        ownership = body(self.plot, "plot_response_column_owned")
        self.assertIn("note_segment(s, 0) > id", ownership)
        self.assertIn("found && !hidden", ownership)
        self.assertEqual(body(self.plot, "fill_audio_column").count("gfx_gradrect"), 2)
        self.assertIn("palette_left(PALETTE_PEAK)", self.plot)
        self.assertIn("palette_right(PALETTE_PEAK)", self.plot)
        self.assertIn("!show_peak ? fill_selected_response(1, 0)", self.plot)

    def test_popup_contains_only_configuration_not_response_details(self):
        popup=body(self.timing,"draw_timing_popup")
        for text in ("Measurement settings","timing_popup_setting","Reset batch"):
            self.assertIn(text,popup)
        for text in ("Response snapshot","First peak ·","Max peak ·","Batch statistics","loop(4"):
            self.assertNotIn(text,popup)
        self.assertIn("y >= g_cal_popup_body", body(self.timing, "timing_popup_line"))
        self.assertIn("y + CAL_SETTING_HEIGHT <= g_cal_popup_bottom", body(self.timing, "timing_popup_settings_mouse"))
        change = body(self.timing, "timing_setting_change")
        for slider in (14, 15, 16, 19, 21):
            self.assertIn(f"sliderchange(slider{slider})", change)
        self.assertNotIn("cal_put(", self.timing)

    def test_popup_exports_button_geometry_and_full_settings_fit_at_scroll_end(self):
        for field in ("g_cal_popup_close_x", "g_cal_popup_close_y",
                      "g_cal_setting_minus_x", "g_cal_setting_plus_x", "g_cal_setting_button_w"):
            self.assertIn(field, self.timing)
        for height in (360, 420, 800):
            popup_h=min(310,height-24)
            visible_body=popup_h-44-28
            scroll=max(0,224-visible_body)
            self.assertLessEqual(192-scroll+24,visible_body)
        change = body(self.timing, "timing_setting_change")
        self.assertIn("min(-6, max(-96, slider21", change)
        self.assertIn("min(-6, max(-96, slider14", change)
        self.assertIn("min(5000, max(10, slider15", change)
        self.assertIn("min(500, max(1, slider16", change)

    def test_footer_is_current_capture_not_pinned_history_and_no_forward_calls(self):
        footer = body(self.timing, "timing_footer")
        self.assertIn("k = g_cal_active_trial >= 0", footer)
        self.assertNotIn("g_cal_selected", footer)
        for text in ("No MIDI captured", "No MIDI in view", "Waiting for Onset", "Waiting for Quiet",
                     "Capture incomplete", "Updating", "Batch median (%s)"):
            self.assertIn(text, footer)
        self.assertIn("slider13 && ready && !timing_settings_pending() ?", footer)
        self.assertIn("#cal_footer_medians", body(self.plot, "draw_status"))
        timing_names = re.findall(r"function (\w+)\(", self.timing)
        for name in timing_names:
            self.assertNotRegex(self.plot, rf"\b{re.escape(name)}\(")

    def test_inspection_holds_reader_copies_without_changing_capture(self):
        main = (SRC / "bloomscope.jsfx").read_text()
        held = main.split("g_inspection_frame_held ? (", 1)[1].split(") : (", 1)[0]
        self.assertNotIn("snapshot_capture(", held)
        self.assertNotIn("snapshot_midi(", held)
        self.assertNotIn("snapshot_calibration(", held)
        for name in ("inspection_open", "inspection_guard", "inspection_close", "timing_popup_close"):
            self.assertNotRegex(body(self.timing, name), r"slider1\s*=")
        for filename in ("bloomscope_capture.jsfx-inc", "bloomscope_calibration.jsfx-inc", "bloomscope_midi.jsfx-inc"):
            self.assertNotIn("g_inspection_valid", (SRC / filename).read_text())

    def test_snapshot_invalidates_on_reset_rate_or_measurement_change(self):
        guard = body(self.timing, "inspection_guard")
        for condition in ("srate != g_inspection_rate", "cap_history_generation", "cal_epoch", "timing_settings_pending()"):
            self.assertIn(condition, guard)
        self.assertIn("inspection_close()",guard)
        self.assertIn('"Snapshot reset"', guard)
        capture = (SRC / "bloomscope_capture.jsfx-inc").read_text()
        reset = body(capture, "capture_reset_data")
        self.assertIn("atomic_add(cap_history_generation, 1)", reset)
        self.assertNotIn("cap_history_generation", body(capture, "capture_drop_hop"))

    def test_settings_remain_accessible_without_a_gesture(self):
        helper = (SRC / "bloomscope_help.jsfx-inc").read_text()
        self.assertIn("Measurement settings", helper)
        self.assertIn("choice == 21 ? timing_open_settings()", helper)
        settings = body(self.timing, "timing_open_settings")
        self.assertNotIn("g_inspection_valid = 0",settings)
        self.assertIn("g_cal_details_subject = -1", settings)
        row = body(self.timing, "timing_row_layout")
        self.assertNotIn("timing_row_text(8", row)
        self.assertNotIn("timing_row_text(7", row)

    def test_settings_popup_works_when_measurements_are_disabled(self):
        draw = body(self.timing, "draw_timing_popup")
        self.assertIn("g_cal_details ?",draw)
        self.assertIn("g_cal_popup_drawn=1",draw)
        self.assertIn("!slider13 && g_inspection_valid ? inspection_close()",body(self.timing,"timing_mouse"))

    def test_rejected_joint_frame_has_no_timing_values(self):
        row=body(self.timing,"timing_row_layout")
        self.assertIn("g_cal_row_data=ready&&g_timing_frame_ready&&",row)
        self.assertIn('!ready||!g_timing_frame_ready ? "Measurements updating"',row)

    def test_landmark_keys_append_to_existing_legend_without_new_band(self):
        legend=body(self.timing,"draw_landmark_legend")
        self.assertIn("g_legend_next_x1 : g_legend_next_x0",legend)
        self.assertIn("g_legend_next_y1 : g_legend_next_y0",legend)
        self.assertIn("x=g_plot_x+6;y+=g_legend_row_height",legend)
        self.assertIn("y+th<=ev_panel_y(p)+g_panel_h-2",legend)
        self.assertNotIn("gfx_line(",legend)
        self.assertNotIn("gfx_rect(",legend)
        self.assertNotIn("g_landmark_h",body(self.layout,"calculate_layout"))

    def test_held_footer_preserves_current_risk_and_compact_diagnosis(self):
        footer=body(self.timing,"timing_footer")
        held=footer.split("g_inspection_valid ? (",1)[1]
        for text in ("Repeat range too short","Capture unavailable","Capture incomplete","New batch pending"):
            self.assertIn(text,held)
        self.assertIn("strcpy(#cal_footer_compact,#cal_footer_context)",held)

    def test_midi_duration_is_real_or_explicitly_missing_and_never_ellipsized(self):
        row=body(self.timing,"timing_row_layout")
        self.assertIn('"Duration %.1f ms",1000*(off-on)',row)
        self.assertIn('"Open gate · off pending"',row)
        self.assertIn('"No matched off"',row)
        self.assertIn("w<=g_plot_w-6",row)
        self.assertNotIn("timing_text(#timing_gate_caption",row)

    def test_peak_projection_is_read_only_and_respects_drawn_segments(self):
        prepare=body(self.plot,"prepare_peak_marker_projection")
        project=body(self.plot,"plot_peak_y_at_time")
        self.assertIn("aggregate(src)",prepare)
        self.assertIn("mem[MEM_CAL_MARK_Y+slot]=g_peak_project_y",prepare)
        self.assertNotIn("cal_put(",prepare)
        self.assertIn("!mem[MEM_COLS_BRK+b]",project)
        self.assertIn("ya+(yb-ya)*(x-a)/(b-a)",project)
        self.assertIn("min(0,max(slider3",project)
        landmark=body(self.timing,"cal_landmark")
        self.assertIn("plot_peak_marker_y(k,kind,panel)",landmark)
        self.assertIn("kind==1||kind==2",landmark)

    def test_peak_projection_precedes_current_frame_hit_testing(self):
        main=(SRC/"bloomscope.jsfx").read_text().split("// Accepted frame layout.",1)[1]
        self.assertLess(main.index("prepare_peak_marker_projection(cal_frame_ok)"),main.index("timing_mouse(cal_frame_ok, frame_ok)"))
        self.assertIn("slider4!=1",body(self.plot,"plot_peak_marker_y"))
        self.assertIn("g_peak_projection_epoch==g_cal_epoch",body(self.plot,"plot_peak_marker_y"))
        self.assertIn("g_peak_projection_now==snap_now_t",body(self.plot,"plot_peak_marker_y"))

    def test_peak_tooltip_distinguishes_measurement_from_projected_symbol(self):
        tooltip=body(self.timing,"timing_hover_content")
        for wording in ("projected onto the visible Peak contour","measurement time/amplitude are unchanged","20 ms RMS","Shared linked time"):
            self.assertIn(wording,tooltip)

    def test_native_probe_embeds_valid_production_publication_code(self):
        from build_timing_host_probe import build
        source = build()
        publication = body(source, "probe_publish_frame")
        self.assertIn("g_inspection_frame_held ?", publication)
        self.assertIn("frame_ok = snapshot_capture()", publication)
        self.assertNotIn("Reader-owned copies", publication)
        self.assertIn("ui_snapshot_hash()==hash", source)
        self.assertIn("cal_sample(amp,-amp);capture_sample(amp,-amp)", source)

    def test_gui_function_definitions_precede_their_calls(self):
        names = re.findall(r"function (\w+)\(", self.timing)
        stripped = re.sub(r'"(?:\\.|[^"\\])*"|//[^\n]*', '', self.timing)
        for name in names:
            definition = stripped.index(f"function {name}(")
            for match in re.finditer(rf"\b{name}\(", stripped):
                self.assertGreaterEqual(match.start(), definition)
        # Cheap syntax guard, not an EEL compiler/native-host acceptance substitute.
        self.assertEqual(stripped.count("("), stripped.count(")"))
        self.assertNotRegex(stripped, r"[?:]\s*\(\s*\)")


if __name__ == "__main__":
    unittest.main(verbosity=2)
