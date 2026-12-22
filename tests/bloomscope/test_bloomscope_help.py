"""Contextual-help source contracts; these checks do not execute JSFX graphics."""
from pathlib import Path
import re
import unittest

SRC = Path(__file__).resolve().parents[2] / "jsfx" / "bloomscope"


class HelpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main = (SRC / "bloomscope.jsfx").read_text()
        cls.notes = (SRC / "bloomscope_notes.jsfx-inc").read_text()
        cls.help = (SRC / "bloomscope_help.jsfx-inc").read_text()
        cls.renderer = (SRC / "bloomscope_tooltip.jsfx-inc").read_text()
        cls.plot = (SRC / "bloomscope_plot.jsfx-inc").read_text()
        cls.timing = (SRC / "bloomscope_timing.jsfx-inc").read_text()

    def test_packaged_modules_and_final_overlay(self):
        for filename in ("bloomscope_tooltip.jsfx-inc", "bloomscope_help.jsfx-inc"):
            self.assertIn("//   " + filename, self.main)
            self.assertIn("import " + filename, self.main)
        self.assertLess(self.main.index("ctl_draw_menu_items();"),
                        self.main.index("draw_context_help(frame_ok && !g_cal_details && !g_cal_modal_block);"))
        self.assertLess(self.main.index("draw_context_help(frame_ok"), self.main.index("draw_timing_popup(cal_frame_ok)"))

    def test_note_labels_keep_the_measured_dense_threshold(self):
        self.assertIn('gfx_setfont(5,"Arial",TIMING_LABEL_FONT,0)', self.notes)
        self.assertIn('gfx_measurestr("Mg", tw, label_h)', self.notes)
        self.assertIn("row_h >= max(12, label_h)", self.notes)
        self.assertIn("row_h < max(12, label_h)", self.notes)
        self.assertNotIn('"%s ch%d v%d"', self.notes)
        self.assertIn("lx >= label_end + 4 && lx + tw <= right", self.notes)

    def test_dense_and_off_only_hover_without_invented_velocity(self):
        hover = self.notes.index("g_note_hover = k + 1")
        self.assertLess(hover, self.notes.index("row_h >= max(12, label_h)"))
        self.assertIn("g_note_hover = 0", self.notes)
        self.assertIn("note_field(k, 7) ?", self.help)
        self.assertIn("Gesture %d · Note %d · %s (MIDI %d) · velocity %d", self.help)
        self.assertIn('g_snapshot_generation, note_gesture_id(k), note_id(k)', self.help)
        self.assertIn("unmatched note-off", self.help)
        self.assertIn("No start time, velocity or note duration is invented", self.help)

    def test_dwell_suppression_and_snapshot_only_note_data(self):
        self.assertIn("(ready || g_status_hover == 10) && !g_cal_details && !g_cal_modal_block && cbm_open() == 0 && (mouse_cap & 3) == 0", self.help)
        self.assertIn("status_hover_span(10, BLOOMSCOPE_VERSION, version_x)", self.plot)
        about = self.help.split("hit == 10 ? (", 1)[1].split(") : hit == 9", 1)[0]
        self.assertIn(r'sprintf(#help_title, "BloomScope\n%s | ALPHA", BLOOMSCOPE_VERSION)', about)
        self.assertIn(r'#help_compact = "https://github.com/solyarisoftware/reaper/tree/master/jsfx/bloomscope\nby Giorgio Robino";', about)
        self.assertIn('strcat(#help_body, #help_compact);', about)
        self.assertIn('#help_current = "";', about)
        self.assertIn('#help_samples = "";', about)
        self.assertIn("now - help_since >= 0.45", self.help)
        self.assertIn("abs(mouse_x - help_last_x) > 4", self.help)
        self.assertIn("strcmp(#help_previous, #help_identity)", self.help)
        self.assertNotIn("MEM_MIDI_RECORD", self.help)
        self.assertNotIn("mem[", self.help.split("@init", 1)[1])
        self.assertIn("mouse_x >= 0 && mouse_x < gfx_w", self.help)
        self.assertIn("mouse_y >= 0 && mouse_y < gfx_h", self.help)
        self.assertIn("tip_visible = 0", self.help)

    def test_status_hover_uses_only_painted_fields(self):
        status = self.plot.split("function draw_status()", 1)[1]
        field = self.plot.split("function status_field(", 1)[1].split("function draw_status", 1)[0]
        self.assertIn('gfx_setfont(1, "Arial", STATUS_FONT, 0)', status)
        self.assertIn("g_status_hover = 0", status)
        self.assertIn("x + w <= right", field)
        self.assertIn("status_hover_span(id, text, x)", field)
        for ident, text in ((1, "now"), (2, "rms"), (3, "hold"), (4, "window"), (5, "state")):
            self.assertIn(f"status_field({ident}, #ev_{text},", status)
        self.assertIn("status_field(8, #cal_footer_medians", status)
        self.assertIn("mouse_x < x + w", self.plot)
        self.assertIn("mouse_y < g_status_y + h", self.plot)
        self.assertIn('strcpy(#status_hover_current, text)', self.plot)
        self.assertIn("help_status_content(g_status_hover)", self.help)

    def test_single_footer_admits_context_before_whole_numeric_fields(self):
        status = self.plot.split("function draw_status()", 1)[1]
        self.assertIn('gfx_setfont(1, "Arial", STATUS_FONT, 0)', status)
        self.assertLess(status.index("status_field(5"), status.index("status_field(8"))
        self.assertLess(status.index("status_field(8"), status.index("status_field(1"))
        for label in ("Peak now %.1f dBFS", "RMS now %.1f dBFS", "Window max %.1f dBFS"):
            self.assertIn(label, status)
        self.assertIn("#cal_footer_medians_compact", status)
        field = self.plot.split("function status_field(", 1)[1].split("function draw_status", 1)[0]
        self.assertNotIn("strcpy_substr", field)
        self.assertIn("x + w <= right", field)

    def test_menu_groups_are_plugin_actions_not_duplicate_controlbar_actions(self):
        menu = self.help.split("function help_guide_menu(", 1)[1].split(
            "function help_control_content(", 1)[0]
        for group in (">MIDI display", ">MIDI guides", ">Gesture timing", ">Calibration unit", ">Colors"):
            self.assertIn(group, menu)
        for text in ("slider12 = choice - 14", "slider10 = choice - 20", "choice == 24",
                     "slider19 = choice - 25", "choice == 27", "slider17 = 1",
                     "choice == 38 ? palette_load()", "slider20 = choice - 36"):
            self.assertIn(text, menu)
        for group in (">Tooltips|%sOff (default)|<%sOn",):
            self.assertIn(group, menu)
        # Word boundaries: slider20 must not be mistaken for slider2.
        for parameter in ("slider1", "slider2", "slider4", "slider6", "slider8"):
            self.assertIsNone(re.search(rf"\b{parameter}\b", menu),
                              f"the menu must not write {parameter}")
        self.assertNotIn("capture_reset(", menu)
        self.assertIn("!g_cal_details && !g_cal_modal_block", menu)

    def test_audio_menu_leaves_match_slider_values_and_dispatch(self):
        menu = self.help.split('sprintf(#help_guide_menu,', 1)[1]
        format_and_args, dispatch = menu.split('gfx_showmenu(#help_guide_menu)', 1)
        groups = [
            ('Floor', ['-96 dBFS', '-72 dBFS', '-60 dBFS (default)', '-48 dBFS', '-36 dBFS', '-24 dBFS'],
             3, [-96, -72, -60, -48, -36, -24], 1, 6, 'choice == 1 ? -96 : -72 + (choice - 2) * 12'),
            ('RMS smoothing', ['hop', '30 ms (default)', '100 ms', '300 ms'], 5, range(4), 7, 10, 'choice - 7'),
            ('Audio grid', ['Full', 'Levels', 'Off (default)'], 9, range(3), 11, 13, 'choice - 11'),
        ]
        for name, leaves, slider, values, start, end, expr in groups:
            leaf_text = '|'.join(['%s' + leaf for leaf in leaves[:-1]] + ['<%s' + leaves[-1]])
            self.assertIn(f'>{name}|{leaf_text}', format_and_args)
            self.assertEqual(re.findall(rf'slider{slider} == (-?\d+) \? "!"', format_and_args),
                             list(map(str, values)))
            self.assertRegex(dispatch, rf'choice >= {start} && choice <= {end} \? \(\s*'
                             rf'slider{slider} = {re.escape(expr)};\s*sliderchange\(slider{slider}\);')
        self.assertIn('choice == 35 ? timing_open_settings()', dispatch)

    def test_strip_visibility_toggle_is_available_without_capture(self):
        menu = self.help.split('function help_guide_menu()', 1)[1].split('function help_control_content(', 1)[0]
        self.assertIn('%sShow MIDI strip (default: Off)', menu)
        self.assertIn('slider22 ? "!" : ""', menu)
        self.assertRegex(menu, r'choice == 23 \? \(\s*slider22 = 1 - slider22; sliderchange\(slider22\);\s*\)')
        self.assertNotIn('frame_ok', menu)
        self.assertIn('help_guide_menu();', self.main)
        self.assertIn('slider22:0<0,1,1{Off,On}>-Show MIDI strip', self.main)

    def test_plot_label_menu_uses_one_saved_parameter(self):
        self.assertIn('slider23:1<0,2,1{Velocity,Pitch + velocity,Full callout}>-Plot MIDI labels', self.main)
        self.assertIn('>Plot MIDI labels|%sVelocity|%sPitch + velocity (default)|<%sFull callout', self.help)
        self.assertIn('slider23 == 0 ? "!" : "", slider23 == 1 ? "!" : "", slider23 == 2 ? "!" : ""', self.help)
        self.assertRegex(self.help, r'choice >= 17 && choice <= 19 \? \(\s*slider23 = choice - 17; sliderchange\(slider23\);')

    def test_menu_default_labels_follow_fresh_slider_values(self):
        defaults = [(3, -60, '-60 dBFS'), (5, 1, '30 ms'), (9, 2, 'Off'),
                    (12, 0, 'Timing'), (23, 1, 'Pitch + velocity'), (10, 2, 'Linked to MIDI'), (19, 1, 'Gesture'),
                    (14, -60, '-60 dBFS'), (20, 0, 'Off')]
        menu = self.help.split('sprintf(#help_guide_menu,', 1)[1].split('gfx_showmenu(#help_guide_menu)', 1)[0]
        expected = [text for _, _, text in defaults]
        self.assertEqual(re.findall(r'%s([^|"\n]+) \(default\)', menu), expected)
        for slider, value, _ in defaults + [(13, 0, 'Off')]:
            self.assertRegex(self.main, rf'(?m)^slider{slider}:{value}<')
        self.assertIn('>Gesture timing|%sShow lane (default: Off)', menu)

    def test_calibration_unit_labels_keep_saved_value_order(self):
        self.assertIn('slider19:1<0,1,1{Isolated notes,Gesture}>-Calibration unit', self.main)
        self.assertIn('>Calibration unit|%sIsolated notes|<%sGesture (default)', self.help)
        self.assertIn('slider19 == 0 ? "!" : "", slider19 == 1 ? "!" : ""', self.help)
        self.assertIn('slider19 = choice - 25; sliderchange(slider19);', self.help)
        self.assertIn('g_cal_mode ? "Gesture" : "Isolated notes"', self.timing)
        self.assertIn('slider19 ? "Gesture" : "Isolated notes"', self.timing)

    def test_the_context_menu_is_announced_in_the_bar(self):
        """Every cell packed left, then the sentence; no flash, no status field."""
        self.assertIn('#ctl_menu_hint = "more options: right-click on the plot area";', self.main)
        self.assertIn("cbm_group_right(0);   // every cell packed left, then the menu hint",
                      self.main)
        layout = self.main.split("function ctl_layout() (", 1)[1].split("// Drawn after", 1)[0]
        self.assertIn("cbm_layout(PLOT_LEFT, g_content_right - PLOT_RIGHT, CTRL_BAR_TOP", layout)
        self.assertNotIn("CTRL_CELL_GAP)", layout)          # nothing is reserved
        hint = self.main.split("function ctl_draw_menu_hint() local(w, h, x) (", 1)[1].split("\n);", 1)[0]
        # Immediately after the last cell, and only where it fits whole.
        self.assertIn("x = PLOT_LEFT + cbm_total() + CTRL_CELL_GAP;", hint)
        self.assertIn("x + w <= g_content_right - PLOT_RIGHT ? (", hint)
        self.assertIn("gfx_r = 0.42; gfx_g = 0.43; gfx_b = 0.47", hint)
        self.assertIn("cbm_has_labels() && ctl_menu_hint_width() > 0 ? (", hint)
        # cbm_draw paints the bar band across the whole canvas: the hint goes after it.
        self.assertIn("cbm_draw();\nctl_draw_menu_hint();", self.main)
        # The width of the packed cells comes from the bar module itself.
        bar = (SRC / "bloomscope_controlbar.jsfx-inc").read_text()
        self.assertIn("function cbm_total() ( mem[g_cbm_base + CBM_TOTAL] );", bar)
        # The earlier affordances are gone: no plot flash, no status field.
        self.assertNotIn("draw_menu_hint", self.plot)
        self.assertNotIn("g_menu_seen", self.plot)
        self.assertNotIn("#ev_menu", self.plot)
        self.assertNotIn("g_menu_seen", self.help)
        self.assertNotIn("right-click for options", self.plot)

    def test_independent_quiet_threshold_menu_includes_minus_72(self):
        menu = self.help.split("function help_guide_menu(", 1)[1].split("function help_control_content", 1)[0]
        self.assertIn(">Quiet threshold|%s-72 dBFS|%s-60 dBFS", menu)
        self.assertIn("choice >= 28 && choice <= 34", menu)
        self.assertIn("slider14 = choice == 28 ? -72 : -60 + (choice - 29) * 6", menu)
        self.assertIn("sliderchange(slider14)", menu)
        self.assertNotIn("slider21 =", menu)  # Quiet control never changes Onset
        self.assertIn("Show lane", menu)
        self.assertIn("slider13:0<0,1,1>-Show Gesture timing lane", self.main)

    def test_batch_medians_and_help_do_not_require_a_selection(self):
        row = self.timing.split("function timing_row_layout(", 1)[1].split("function timing_popup_layout", 1)[0]
        self.assertIn("cal_statistics()", row)
        self.assertIn("timing_footer(ready,g_timing_frame_ready)", row)
        self.assertIn("Batch median (%s)", self.timing)
        self.assertNotIn('"Batch median"', row)
        self.assertIn('#help_title="Gesture timing"', self.timing)
        self.assertIn("Batch onset %s", self.timing)
        self.assertIn("/ release %s.", self.timing)
        self.assertIn("hit == 8", self.help.split("function help_status_content", 1)[1])
        self.assertIn("Selection never holds publication", self.help)

    def test_tooltips_are_optional_and_off_by_default(self):
        self.assertIn("slider20:0<0,1,1{Off,On}>-Hover tooltips", self.main)
        self.assertIn("strlen(#help_identity) && slider20 && now - help_since >= 0.45", self.help)
        # The hover highlight is not part of the switch: it must keep running.
        self.assertIn("g_cal_marker >= 0 ? g_cal_hover = g_cal_marker", self.timing)
        self.assertIn("g_note_hover = k + 1", self.notes)
        self.assertIn("g_status_hover", self.plot)

    def test_status_help_definitions_and_no_recalculation(self):
        content = self.help.split("function help_status_content", 1)[1].split(
            "function draw_context_help", 1)[0]
        for text in ("before display smoothing", "not a maximum retained since startup",
                     "not time elapsed or loop length", "before the track fader",
                     "does not establish identical waveforms or phase", "L Peak minus R Peak",
                     "no longer than one audio block", "4096-event queue",
                     "output MIDI is not dropped", "Repeat sync helper",
                     "Clear resets this warning", "Increase the Repeat range"):
            self.assertIn(text, content)
        for forbidden in ("aggregate(", "snapshot_capture(", "plot_lpk(", "mem["):
            self.assertNotIn(forbidden, content)

    def test_footer_context_warns_about_current_capture_not_historical_pin(self):
        footer = self.timing.split("function timing_footer(", 1)[1].split("function cal_response_end", 1)[0]
        self.assertIn('slider1 ? "Frozen" : "Live"', footer)
        self.assertIn("loop_overflows > 0 || g_cal_queue_lost", footer)
        self.assertIn("Capture incomplete", footer)
        self.assertIn("!slider1 && play_state == 1 && loop_status == 3", footer)
        self.assertIn("Repeat range too short", footer)
        self.assertIn("k = g_cal_active_trial >= 0", footer)
        self.assertNotIn("g_cal_selected", footer)
        for obsolete in ("loop ready", "loop unavailable", "loop queue capped", "loop too short"):
            self.assertNotIn(obsolete, self.plot)
            self.assertNotIn(obsolete, self.help)

    def test_axis_legends_and_hover_help_have_pointer_anchors_and_compact_prose(self):
        time_axis = self.plot.split("function draw_time_axis()", 1)[1].split(
            "function draw_beat_grid(", 1)[0]
        self.assertIn('gfx_drawstr("dB")', time_axis)
        self.assertIn("gfx_x = g_plot_x - tw - 6; gfx_y = g_time_y", time_axis)
        for identity in ("audio-axis", "velocity-axis"):
            self.assertIn(f'#help_identity = "{identity}"', self.help)
        self.assertIn("mouse_x < g_plot_x", self.help)
        self.assertIn("mouse_x >= g_plot_x + g_plot_w", self.help)
        self.assertEqual(self.help.count("ay = mouse_y - 4; ab = mouse_y + 4"), 3)
        self.assertIn("timing_status_content(g_cal_row_hover)", self.help)
        self.assertIn('sprintf(#help_current, "0 dBFS at top | floor %d dBFS", slider3)', self.help)
        self.assertIn('strlen(#help_compact) ? #help_compact : #help_body', self.help)
        self.assertIn('#help_compact = ""', self.help)
        self.assertIn("combined pre-fader audio, not MIDI velocity or LUFS", self.help)
        self.assertIn("not predicted audio level or sound duration", self.help)

    def test_explanations_and_ccscope_renderer_safety(self):
        for text in ("not LUFS", "not a mono fold-down", "four lines", "two lines",
                     "not a third measurement", "CC1 or CC11", "MIDI 60 = C4",
                     "preserves history", "Axis labels and MIDI event guides remain",
                     "moving average of hop RMS amplitudes"):
            self.assertIn(text, self.help)
        self.assertIn("tip_w = min(520, gfx_w - 12)", self.renderer)
        self.assertIn("tip_h <= room", self.renderer)
        self.assertIn("gfx_mode = old_mode", self.renderer)
        self.assertIn("gfx_a = 1", self.renderer)
        self.assertIn("2c2a7238ad6068ce9ae4824b45f37d820b3ab1e6", self.help)


if __name__ == "__main__":
    unittest.main(verbosity=2)
