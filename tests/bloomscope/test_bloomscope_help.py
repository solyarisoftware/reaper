"""Contextual-help source contracts; these checks do not execute JSFX graphics."""
from pathlib import Path
import re
import unittest

SRC = Path(__file__).resolve().parents[2] / "bloomscope"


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

    def test_larger_pitch_only_labels_and_measured_dense_threshold(self):
        self.assertIn('gfx_setfont(1, "Arial", 16)', self.notes)
        self.assertIn('gfx_measurestr("Mg", tw, label_h)', self.notes)
        self.assertIn("row_h >= max(18, label_h)", self.notes)
        self.assertIn("row_h < max(18, label_h)", self.notes)
        self.assertNotIn('"%s ch%d v%d"', self.notes)
        self.assertIn("lx >= label_end + 4 && lx + tw <= right", self.notes)

    def test_dense_and_off_only_hover_without_invented_velocity(self):
        hover = self.notes.index("g_note_hover = k + 1")
        self.assertLess(hover, self.notes.index("row_h >= max(18, label_h)"))
        self.assertIn("g_note_hover = 0", self.notes)
        self.assertIn("note_field(k, 7) ?", self.help)
        self.assertIn("velocity %d", self.help)
        self.assertIn("unmatched note-off", self.help)
        self.assertIn("No start time, velocity or note duration is invented", self.help)

    def test_dwell_suppression_and_snapshot_only_note_data(self):
        self.assertIn("ready && !g_cal_details && !g_cal_modal_block && cbm_open() == 0 && (mouse_cap & 3) == 0", self.help)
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
        self.assertIn('gfx_setfont(1, "Arial", STATUS_FONT, 0)', status)
        self.assertIn("g_status_hover = 0", status)
        self.assertIn("hx = show_now ? status_hover_span(1, #ev_now, g_plot_x)", status)
        self.assertIn("show_window ? status_hover_span(4", status)
        self.assertIn("fit ? (\n    hx = status_hover_span(2, #ev_rms, hx);", status)
        for field, text in ((3, "hold"), (4, "window"), (5, "state"),
                            (6, "position"), (7, "flag")):
            self.assertIn(f"status_hover_span({field}, #ev_{text},", status)
        self.assertIn("mouse_x < x + w", self.plot)
        self.assertIn("mouse_y < g_status_y + h", self.plot)
        self.assertIn('strcpy(#status_hover_current, text)', self.plot)
        self.assertIn('"status:%d", g_status_hover', self.help)
        self.assertIn("help_status_content(g_status_hover)", self.help)

    def test_audio_and_timing_rows_share_font_and_audio_prefix(self):
        layout = (SRC / "bloomscope_layout.jsfx-inc").read_text()
        timing = (SRC / "bloomscope_timing.jsfx-inc").read_text()
        status = self.plot.split("function draw_status()", 1)[1]
        self.assertIn("STATUS_FONT = 16", layout)
        self.assertIn("CAL_ROW_FONT = STATUS_FONT", timing)
        self.assertIn('gfx_setfont(1, "Arial", STATUS_FONT, 0)', status)
        self.assertIn('"Audio amplitude · now %.1f dB"', status)
        self.assertIn('"Audio amplitude · now L %.1f / R %.1f dB"', status)
        self.assertIn("tw > g_plot_w", status)
        self.assertIn('strcpy(#ev_stat_alt, #ev_now); show_window = 0', status)
        self.assertIn('#ev_stat_alt = "Audio amplitude"; show_now = 0', status)

    def test_menu_groups_are_plugin_actions_not_duplicate_controlbar_actions(self):
        menu = self.help.split("function help_guide_menu(", 1)[1].split(
            "function help_control_content(", 1)[0]
        for group in (">MIDI display", ">MIDI guides", ">MIDI→audio timing", ">Calibration unit", ">Colors"):
            self.assertIn(group, menu)
        for text in ("slider12 = choice - 1", "slider10 = choice - 4", "choice == 7",
                     "slider19 = choice - 8", "choice == 10", "slider17 = 1",
                     "choice == 11 ? palette_load()", "slider20 = choice - 12"):
            self.assertIn(text, menu)
        for group in (">Tooltips|%sOff|<%sOn",):
            self.assertIn(group, menu)
        # Word boundaries: slider20 must not be mistaken for slider2.
        for parameter in ("slider1", "slider2", "slider3", "slider4", "slider5",
                          "slider6", "slider8", "slider9", "capture_reset()"):
            self.assertIsNone(re.search(rf"\b{re.escape(parameter)}\b", menu),
                              f"the menu must not write {parameter}")
        self.assertIn("!g_cal_details && !g_cal_modal_block", menu)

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

    def test_calibration_threshold_is_in_the_menu(self):
        """The threshold was reachable only from REAPER's Param list."""
        self.assertIn('">Calibration threshold|%s-60 dBFS|%s-54 dBFS|%s-48 dBFS|%s-42 dBFS|%s-36 dBFS|<%s-30 dBFS"',
                      self.help)
        self.assertIn("slider14 == -60 ? \"!\" : \"\", slider14 == -54", self.help)
        self.assertIn("choice >= 14 && choice <= 19 ? (", self.help)
        self.assertIn("slider14 = choice == 14 ? -60 : choice == 15 ? -54 : choice == 16 ? -48 :", self.help)
        self.assertIn("sliderchange(slider14);", self.help)

    def test_batch_medians_are_readable_without_a_selection(self):
        """The row is a statistics readout, not only a selected-response view."""
        self.assertIn("g_cal_row_batch = ready && !slider17 && !g_cal_row_data && g_cal_row_have;",
                      self.timing)
        self.assertIn("m = 0; loop(4, mem[MEM_CAL_STATS + m * 4] > 0 ? g_cal_row_have = 1; m += 1;);",
                      self.timing)
        row = self.timing.split("function timing_row_text(", 1)[1].split("function timing_row_field(", 1)[0]
        self.assertIn("g_cal_row_batch && !g_cal_row_data ? (", row)
        self.assertIn('"Batch · %d %s"', row)
        self.assertIn('"%s %s (%d)"', row)
        self.assertIn("count = mem[MEM_CAL_STATS + m * 4];", row)
        self.assertIn("median = mem[MEM_CAL_STATS + m * 4 + 1];", row)
        # The layouts and the paint branch admit the batch row.
        layout = self.timing.split("function timing_row_layout(", 1)[1]
        self.assertIn("loop(g_cal_row_data || g_cal_row_batch ? 6 : 1,", layout)
        self.assertIn("g_cal_row_data || g_cal_row_batch ? (\n      i = 0;", layout)
        self.assertIn("!g_cal_row_data && !g_cal_row_batch ?", layout)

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

    def test_status_warns_only_about_known_capture_risks(self):
        status = self.plot.split("function draw_status()", 1)[1]
        self.assertIn('slider1 ? ( #ev_state = "FROZEN"; ) : ( #ev_state = "live"; )', status)
        self.assertIn('loop_overflows > 0 ? strcat(#ev_state, " | Capture incomplete")', status)
        self.assertIn("!slider1 && play_state == 1 && loop_status == 3", status)
        self.assertIn('strcat(#ev_state, " | Repeat range too short")', status)
        for obsolete in ("loop ready", "loop unavailable", "loop queue capped", "loop too short"):
            self.assertNotIn(obsolete, status)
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
