"""Permanent timeline and reader-only selection contracts; native UI is separate."""
from dataclasses import dataclass
from pathlib import Path
import math
import re
import unittest

SRC = Path(__file__).resolve().parents[2] / "bloomscope"


def body(source, name):
    return source.split(f"function {name}(", 1)[1].split("\nfunction ", 1)[0]


def observation_visible(on, end, now, window, segment, segments):
    own = [s for s in segments if s[0] == segment]
    if not own:
        return False
    a, b = max(on, now - window, own[0][1]), min(end, now, own[0][2])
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
    return max(x, min(x + width, a)), max(x, min(x + width, b))


@dataclass
class Selection:
    selected: int = -1
    previous_left: bool = False

    def frame(self, hover=-1, left=False, ready=True, visible=True, reset=False):
        if reset or (ready and not visible):
            self.selected = -1
        if left and not self.previous_left and ready:
            self.selected = hover
        self.previous_left = left


class SelectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main = (SRC / "bloomscope.jsfx").read_text()
        cls.plot = (SRC / "bloomscope_plot.jsfx-inc").read_text()
        cls.timing = (SRC / "bloomscope_timing.jsfx-inc").read_text()
        cls.notes = (SRC / "bloomscope_notes.jsfx-inc").read_text()
        cls.layout = (SRC / "bloomscope_layout.jsfx-inc").read_text()

    def test_hover_does_not_retarget_click_selection(self):
        model = Selection()
        model.frame(hover=1)
        self.assertEqual(model.selected, -1)
        model.frame(hover=1, left=True)
        model.frame(hover=2)
        self.assertEqual(model.selected, 1)
        mouse = body(self.timing, "timing_mouse")
        self.assertIn("g_cal_hover>=0 ? selection_open(g_cal_hover) : selection_close()", mouse)
        self.assertNotIn("g_cal_selected = latest", mouse)
        self.assertNotIn("g_cal_selected = g_cal_hover", mouse)

    def test_background_click_and_esc_deselect_without_replay(self):
        model = Selection(selected=1)
        model.frame(left=True)
        model.frame(hover=2, left=True)
        self.assertEqual(model.selected, -1)
        self.assertIn("selection_close()", body(self.timing, "timing_popup_key"))
        self.assertIn("timing_prev_left = left", body(self.timing, "timing_mouse"))
        self.assertIn("mouse_wheel == timing_prev_wheel", body(self.timing, "timing_input_guard"))

    def test_rejected_frames_consume_edges_and_never_select_stale_data(self):
        model = Selection()
        model.frame(hover=2, left=True, ready=False)
        model.frame(hover=2, left=True)
        self.assertEqual(model.selected, -1)
        self.assertIn("!g_cal_modal_block && ready && frame_ready", body(self.timing, "timing_mouse"))
        self.assertIn("g_cal_row_data=ready&&g_timing_frame_ready&&", body(self.timing, "timing_row_layout"))

    def test_selection_never_holds_publication_or_writes_freeze(self):
        for obsolete in ("g_inspection_valid", "g_inspection_frame_held", "inspection_open", "inspection_close"):
            self.assertNotIn(obsolete, self.main + self.timing)
        publication = self.main.split("// Snapshot publication boundary.", 1)[1].split("// Accepted frame layout.", 1)[0]
        for name in ("snapshot_capture", "snapshot_midi", "snapshot_calibration"):
            self.assertIn(name + "()", publication)
        for name in ("selection_open", "selection_close", "selection_guard"):
            self.assertNotRegex(body(self.timing, name), r"slider1\s*=")
            self.assertNotIn("cal_put(", body(self.timing, name))

    def test_expired_reset_rate_or_batch_selection_clears_never_retargets(self):
        guard = body(self.timing, "selection_guard")
        for field in ("cap_history_generation", "cal_epoch", "g_selection_rate", "timing_settings_pending()", "!slider13"):
            self.assertIn(field, guard)
        mouse = body(self.timing, "timing_mouse")
        self.assertIn("!mem[MEM_CAL_VISIBLE+g_cal_selected]) ? selection_close()", mouse)
        self.assertNotIn("g_cal_selected = latest", mouse)

    def test_all_groups_are_drawn_without_a_selection(self):
        row = body(self.timing, "timing_row_layout")
        self.assertIn("loop(g_cal_count", row)
        self.assertIn("mem[MEM_CAL_VISIBLE+k] ? (timing_group(k,paint)", row)
        self.assertNotIn("k=g_cal_selected", row)
        self.assertIn('timing_text("Gesture"', row)
        self.assertIn('timing_text("Timing"', row)
        self.assertIn("TIMING_STRIP_HEIGHT = 30", self.layout)
        self.assertIn("TIMING_HEADING_FONT = 13", self.layout)
        self.assertIn("TIMING_BAR_HEIGHT = 12", self.layout)
        self.assertNotIn("TIMING_LANE_GAP", self.layout)

    def test_black_strip_and_aggregate_endpoint_guides(self):
        draw = body(self.timing, "draw_timing_row")
        self.assertIn("gfx_r=0;gfx_g=0;gfx_b=0;gfx_a=1", draw)
        self.assertLess(draw.index("draw_timing_grid()"), draw.index("timing_row_layout(ready,1)"))
        grid = body(self.timing, "draw_timing_grid")
        self.assertIn("draw_beat_grid(-1)", grid)
        self.assertIn("cal_snap_field(k,off ? 4 : 3)", grid)
        self.assertNotIn("note_field(", grid)
        guide = body(self.notes, "draw_note_guide")
        self.assertNotIn("draw_guide_line(x,bottom,g_cal_row_y,off)", guide)
        self.assertIn("draw_timing_bridge_guides();", self.main)
        self.assertIn("g_panel_h,g_cal_row_y,off)", body(self.timing,"draw_timing_bridge_guides"))
        self.assertIn("draw_guide_line(x,g_midi_y,target_y,off)", guide)

    def test_true_scale_zero_short_open_and_window_clipping(self):
        self.assertEqual(bracket(2, 4, 5, 5, 46, 300), (166, 286))
        self.assertEqual(bracket(-1, 4, 5, 5, 46, 300), (46, 286))
        self.assertEqual(bracket(4, 4, 5, 5, 46, 300), (286, 286))
        self.assertIsNone(bracket(4, 3, 5, 5, 46, 300))
        lane = body(self.timing, "timing_segment")
        self.assertIn("ev_x_of_time(start", lane)
        self.assertIn("ev_x_of_time(finish", lane)
        self.assertIn("paint && x2>x1", lane)
        self.assertIn("gfx_rect(x1,y,x2-x1,TIMING_BAR_HEIGHT)", lane)
        self.assertNotIn("max(1", lane)
        tick = body(self.timing, "timing_midi_tick")
        self.assertIn("visible=cal_response_time_visible(k,t)", tick)

    def test_numeric_labels_fit_whole_inside_correct_phase(self):
        label = body(self.timing, "timing_label")
        self.assertIn("gfx_measurestr(text,w,h)", label)
        self.assertIn("w+6<=right-left", label)
        self.assertIn("h<=TIMING_BAR_HEIGHT", label)
        self.assertIn("gfx_r=0;gfx_g=0;gfx_b=0", label)
        self.assertNotIn("timing_text(", label)
        self.assertNotIn("…", label)
        group = body(self.timing, "timing_group")
        labels = body(self.timing, "timing_body_labels")
        self.assertIn("!fit_l", labels)
        self.assertIn("timing_label(#timing_l_label,b1,split,y,2)", labels)
        self.assertIn("timing_label(#timing_b_label,body_left,b2,y,paint && g_timing_body_state==TIMING_STATE_INTERRUPTED ? 2 : paint)", labels)
        self.assertIn('sprintf(#timing_b_label,"B%s"', group)
        self.assertIn("timing_midi_tick(k,on,y,0,paint)", group)
        self.assertIn("g_timing_gate_closed ? timing_midi_tick(k,off,y,1,paint)", group)
        for name in ("g_timing_span", "g_timing_gate_caption", "#timing_audio_caption"):
            self.assertNotIn(name, group)

    def test_integer_ms_rounding_is_display_only(self):
        fmt = body(self.timing, "timing_phase_value")
        self.assertIn("floor(value+0.5)", fmt)
        self.assertIn('value<0 ? #timing_value="—"', fmt)
        self.assertIn('TIMING_STATE_PROVISIONAL ? "*"', fmt)
        self.assertIn('TIMING_STATE_INTERRUPTED ? "!"', fmt)
        self.assertIn("floor(value + 0.5)", body(self.timing, "timing_format_value"))
        engine = (SRC / "bloomscope_calibration.jsfx-inc").read_text()
        self.assertNotIn("floor(", body(engine, "cal_metric"))
        self.assertEqual(math.floor(24.499 + .5), 24)
        self.assertEqual(math.floor(24.5 + .5), 25)

    def test_span_and_midi_duration_are_independent_tooltip_values(self):
        interval = body(self.timing, "timing_audio_intervals")
        self.assertIn("g_timing_span=1000*(quiet-onset)", interval)
        self.assertIn("g_timing_body=1000*(g_timing_body_end-onset)", interval)
        hover = body(self.timing, "timing_hover_content")
        self.assertIn("MIDI Duration %s · Audio Span %s", hover)
        self.assertIn("1000*(g_timing_gate_off-g_timing_gate_on)", body(self.timing, "timing_midi_interval"))

    def test_body_and_release_missing_endpoints_are_not_finalized(self):
        intervals = body(self.timing, "timing_audio_intervals")
        for token in ("has_quiet ? quiet : observed", "has_off ? off : observed",
                      "g_timing_release_state=has_quiet ? TIMING_STATE_COMPLETE : open_state",
                      "observed>off", "g_timing_latency<0||onset<=off", "cal_metric(k,3)<0"):
            self.assertIn(token, intervals)
        for write in ("cal_put(", "sliderchange(", "mem["):
            self.assertNotIn(write, intervals)

    def test_accepted_segment_ownership_masks_old_passes_not_uncovered_tails(self):
        self.assertTrue(observation_visible(0, 12, 14, 5, 1, [(1, 0, 20)]))
        self.assertFalse(observation_visible(0, 12, 14, 5, 1, [(1, 0, 20), (2, 8, 15)]))
        self.assertTrue(observation_visible(0, 12, 14, 5, 1, [(1, 0, 20), (2, 10, 11)]))
        owned = body(self.timing, "timing_owned_segment")
        self.assertIn("note_segment_published", owned)
        self.assertIn("note_segment(j,0)>id", owned)
        self.assertIn("cover+1/max(srate,1)", owned)
        self.assertIn("g_timing_x2-g_timing_x1>width", owned)

    def test_excluded_groups_remain_selectable_without_fake_metrics(self):
        state = body(self.timing, "timing_state")
        for label in ('"Non-isolated"', '"Context missing"', '"Excluded"'):
            self.assertIn(label, state)
        fill = body(self.timing, "prepare_response_fill")
        self.assertNotIn("CAL_BAD", fill)
        self.assertIn("g_response_subject=k", fill)
        self.assertIn("g_hover_subject=k", fill)
        self.assertIn("cal_metric(k,0)>=0 ? cal_snap_field(k,5) : cal_snap_field(k,3)", body(self.timing, "timing_fill_bounds"))
        self.assertIn('"Observed post-off"', body(self.timing, "timing_audio_caption"))

    def test_stable_and_hover_fill_preserve_lr_contours_and_landmark_palette(self):
        fill = body(self.plot, "fill_audio_column")
        self.assertIn("palette_midi(g_cal_selected>=0 ? 0.28 : 0.14)", fill)
        self.assertIn("palette_midi(0.14)", fill)
        self.assertNotIn("palette_landmarks(", fill)
        self.assertIn("plot_response_column_owned(x,g_response_subject)", fill)
        self.assertIn("plot_response_column_owned(x,g_hover_subject)", fill)
        for token in ("palette_left(PALETTE_PEAK)", "palette_right(PALETTE_PEAK)", "!show_peak ? fill_selected_response(1, 0)"):
            self.assertIn(token, self.plot)

    def test_selected_details_replace_optional_audio_not_capture_context(self):
        details = body(self.timing, "timing_selection_footer")
        self.assertIn("k=g_cal_selected", details)
        self.assertNotIn("k=g_cal_hover", details)
        self.assertIn("timing_audio_caption()", details)
        self.assertNotIn("g_timing_gate_caption", details)
        status = body(self.plot, "draw_status")
        self.assertIn("#cal_footer_context", status)
        self.assertIn("status_field(9,#cal_footer_selection_compact", status)
        self.assertIn('status_timing_field("Latency ",#timing_latency_text', status)
        self.assertIn('status_timing_field("Body ",#timing_body_text', status)
        colors = body(self.plot, "status_timing_field")
        self.assertIn("TIMING_STATE_INTERRUPTED ? palette_unpack(0xFF7B72", colors)
        self.assertIn("TIMING_STATE_PROVISIONAL ? palette_unpack(0xE3B341", colors)
        self.assertIn("snap_n > 0 && !strlen(#cal_footer_selection)", status)
        self.assertIn("#cal_footer_medians", status)

    def test_statistics_keep_finalized_precise_batch_values(self):
        stats = body(self.timing, "cal_statistics")
        self.assertIn("value = cal_batch_metric(k, m)", stats)
        self.assertNotIn("cal_metric(k, m)", stats)
        self.assertNotIn("g_cal_selected", stats)
        self.assertIn("n % 2 ? mem[base + mid]", stats)
        self.assertIn("CAL_BAD | CAL_BASELINE_UNVERIFIED", stats)
        self.assertNotIn("floor(value", stats)

    def test_footer_context_is_current_and_retains_capture_risk(self):
        footer = body(self.timing, "timing_footer")
        self.assertIn("k = g_cal_active_trial >= 0", footer)
        self.assertNotIn("g_cal_selected", footer)
        for text in ("Repeat range too short", "Capture unavailable", "Capture incomplete", "Updating", "New batch pending"):
            self.assertIn(text, footer)
        for name in re.findall(r"function (\w+)\(", self.timing):
            self.assertNotRegex(self.plot, rf"\b{re.escape(name)}\(")

    def test_settings_popup_is_modal_and_independent_of_selection(self):
        popup = body(self.timing, "draw_timing_popup")
        self.assertIn("g_cal_details ?", popup)
        self.assertIn("g_cal_popup_drawn=1", popup)
        self.assertIn("Measurement settings", popup)
        self.assertNotIn("selection_close(", body(self.timing, "timing_popup_close"))
        self.assertIn("timing_popup_close() : selection_close()", body(self.timing, "timing_popup_key"))
        for slider in (14, 15, 16, 19, 21):
            self.assertIn(f"sliderchange(slider{slider})", body(self.timing, "timing_setting_change"))
        self.assertNotIn("cal_put(", self.timing)

    def test_legend_uses_shared_corner_linked_landmark_glyphs(self):
        legend = body(self.timing, "draw_landmark_legend")
        for token in ("cal_snap_field(k,24)==cal_snap_field(k,6)", "!(i==2&&coincident)",
                      "g_legend_next_x1 : g_legend_next_x0", "x=g_plot_x+6;y+=g_legend_row_height"):
            self.assertIn(token, legend)
        markers = body(self.timing, "draw_calibration_markers")
        self.assertIn("timing_marker_shape", markers)
        self.assertNotIn("gfx_drawstr(", markers)
        for text in ('"First / Max peak"', '"Onset"', '"First peak"', '"Max peak"', '"Quiet"'):
            self.assertIn(text, body(self.layout, "landmark_legend_text"))

    def test_projection_uses_actual_drawn_peak_without_detector_writes(self):
        project = body(self.plot, "plot_peak_y_at_time")
        self.assertIn("!mem[MEM_COLS_BRK+b]", project)
        self.assertIn("ya+(yb-ya)*(x-a)/(b-a)", project)
        prepare = body(self.plot, "prepare_peak_marker_projection")
        self.assertNotIn("cal_put(", prepare)
        self.assertIn("mem[MEM_CAL_MARK_Y+slot]=g_peak_project_y", prepare)
        self.assertIn("kind != 3 || g_cal_db >= slider3", body(self.timing, "cal_landmark"))
        self.assertIn("kind==1||kind==2", body(self.timing, "cal_landmark"))

    def test_native_ui_observes_actual_text_and_fresh_publication(self):
        from build_timing_host_probe import build
        probe = build()
        self.assertIn("function ui_drawstr(text)", probe)
        self.assertIn("ui_publication_test()", probe)
        self.assertIn("snap_written>old_written&&snap_now_t>old_time", probe)
        self.assertIn("g_timing_groups_drawn==3", probe)
        self.assertIn("g_timing_label_fits", probe)
        self.assertIn("gmem[0]=9819", probe)

    def test_gui_definitions_precede_calls_and_have_balanced_sections(self):
        stripped = re.sub(r'"(?:\\.|[^"\\])*"|//[^\n]*', '', self.timing)
        for name in re.findall(r"function (\w+)\(", self.timing):
            definition = stripped.index(f"function {name}(")
            for match in re.finditer(rf"\b{name}\(", stripped):
                self.assertGreaterEqual(match.start(), definition)
        self.assertEqual(stripped.count("("), stripped.count(")"))
        self.assertNotRegex(stripped, r"[?:]\s*\(\s*\)")


if __name__ == "__main__":
    unittest.main()
