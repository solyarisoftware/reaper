"""Offline grid contract/source wiring checks, not an EEL2 or host renderer test.

Run: python3 test/test_bloomscope_grid.py
"""
from pathlib import Path
import re
import unittest

SRC = Path(__file__).resolve().parents[2] / "bloomscope"


def function_body(source, name):
    """Extract an EEL2 function through the next definition/doc boundary."""
    match = re.search(rf"function {name}\([^\n]*", source)
    if not match:
        raise AssertionError(f"Missing function: {name}")
    tail = source[match.start():]
    end = re.search(r"\n(?:function |/\*\*)", tail[1:])
    return tail if end is None else tail[:end.start() + 1]


def response_layout(height, pitches, split=False, measurements=True):
    """Pixel budget transcription; a resize hint preserves the requested View."""
    top = 38
    bottom = height - 24 - (72 if measurements else 0) - 17
    audio_min = 86 if split else 40
    rows = min(8, max(4, (bottom - top - audio_min - 18) // 22))
    midi_h = 18 + 22 * min(pitches, rows) if pitches else 0
    h = bottom - top - midi_h
    short_notes = bool(pitches and h < audio_min)
    if short_notes:
        midi_h = 0
        h = bottom - top
    h = max(h, 1) if short_notes else max(h, 40)
    panel_h = (h - 6) // 2 if split else h
    return panel_h, midi_h, not short_notes and panel_h >= 40


class GridTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main = (SRC / "bloomscope.jsfx").read_text()
        cls.plot = (SRC / "bloomscope_plot.jsfx-inc").read_text()
        cls.notes = (SRC / "bloomscope_notes.jsfx-inc").read_text()
        cls.capture = (SRC / "bloomscope_capture.jsfx-inc").read_text()

    def test_window_ladder_and_adaptive_ring(self):
        """60 s is offered; the ring takes what memory allows and says so."""
        self.assertIn("mem[MEM_WIN_LIST + 6] = 60;", self.main)
        self.assertIn("cbm_list(1, MEM_WIN_LIST, 7);", self.main)
        self.assertIn("MEM_FLOOR_LIST = MEM_WIN_LIST + 7;", self.main)
        self.assertIn("cbm_cell(1, 0, 1, 60, 10);", self.main)
        self.assertIn('i == 1 ? ( #ctl_val_w = "60s"; )', self.main)
        self.assertIn("CAP_MAX_WINDOW = 60", self.capture)
        self.assertIn("CAP_MIN_HOLD = 5", self.capture)
        init = function_body(self.capture, "capture_init")
        self.assertIn("cap_capacity > stride ? cap_capacity = stride;", init)
        self.assertIn("cap_capacity >= CAP_MIN_HOLD * srate / CAP_HOP", init)
        # The status line never lets a window pass for history it does not hold.
        status = function_body(self.plot, "draw_status")
        self.assertIn("held = snap_n > 1 ? snap_now_t - plot_time(0) : 0;", status)
        self.assertIn("held >= 1 && held < slider2 - 1 ?", status)
        self.assertIn('"%d s · holding %.0f s"', status)
        self.assertIn("floor(slider2), held)", status)

    def test_appended_parameter_preserves_old_slider_meanings(self):
        self.assertIn("slider9:0<0,2,1{Full,Levels,Off}>-Audio grid", self.main)
        self.assertIn("slider8:0<0,1,1>-Clear history", self.main)
        self.assertIn("slider2:10<1,60,1>-Time window (seconds)", self.main)
        self.assertIn("cbm_init(MEM_CBM_BASE, 8)", self.main)

    def test_a_cell_without_a_value_has_no_empty_slot(self):
        """FREEZE and CLEAR are their label: no reserved value width."""
        bar = (SRC / "bloomscope_controlbar.jsfx-inc").read_text()
        measure = function_body(bar, "cbm_measure_cells")
        # Measuring "" does not reset the destination, so both start at zero.
        self.assertIn("key_w = 0; tw = 0;", measure)
        self.assertIn("gfx_measurestr(#cbm_str, key_w, th);", measure)
        self.assertIn("w += key_w;", measure)
        self.assertIn("tw > 0 ? ( w += (key_w > 0 ? 8 : 0) + tw );", measure)
        self.assertNotIn("w += tw + 8;", measure)

    def test_control_mapping_and_text(self):
        mapping = function_body(self.main, "ctl_slider_number")
        self.assertIn("i == 6 ? 9", mapping)
        self.assertIn("i == 7 ? 1 : 8", mapping)
        self.assertIn("s == 9 ? slider9", function_body(self.main, "ctl_slider_value"))
        self.assertIn("slider9 = v; sliderchange(slider9)",
                      function_body(self.main, "ctl_slider_write"))
        self.assertIn("cbm_cell(6, 4, 0, 2, 0)", self.main)
        # Detector, View and Grid are cycles: a click steps, no dropdown, no caret.
        self.assertIn("cbm_cell(2, 4, 0, 2, 2)", self.main)
        self.assertNotIn("cbm_cell(2, 1, 0, 2, 2)", self.main)
        self.assertIn("cbm_cell(5, 4, 0, 2, 0)", self.main)
        self.assertIn('"GRID"', function_body(self.main, "ctl_key_text"))
        for text in ('"Full"', '"Levels"', '"Off"'):
            self.assertIn(text, function_body(self.main, "ev_grid_text"))
        for name in ("ctl_value_text", "ctl_item_text"):
            self.assertIn("ev_grid_text(v)", function_body(self.main, name))
        self.assertIn('"Levels"', function_body(self.main, "ctl_value_widest"))

    def test_compact_bar_keeps_toggle_words_but_hides_cycle_keys(self):
        bar = (SRC / "bloomscope_controlbar.jsfx-inc").read_text()
        keys = function_body(bar, "cbm_shows_key")
        self.assertIn("cbm_kind(i) == 2 || cbm_kind(i) == 3", keys)
        self.assertIn("cbm_has_labels()", keys)
        self.assertNotIn("cbm_kind(i) >= 2", keys)

    def test_temporal_grid_disabled_before_history_scan(self):
        grid = function_body(self.plot, "draw_panel_grid")
        self.assertIn("slider9 == 0 ? draw_beat_grid(p);", grid)
        self.assertIn("slider9 == 0 && snap_n > 0 ?", grid)

    def test_level_lines_optional_but_labels_and_borders_unconditional(self):
        grid = function_body(self.plot, "draw_panel_grid")
        self.assertIn("slider9 != 2 ? gfx_line(g_plot_x, y, g_plot_x + g_plot_w, y);", grid)
        self.assertIn('sprintf(#ev_lbl, "%d", db)', grid)
        self.assertIn("gfx_drawstr(#ev_lbl)", grid)
        self.assertIn("// Border, drawn last", grid)
        self.assertNotIn("slider9", function_body(self.plot, "draw_time_axis"))

    def test_timing_strip_follows_axis_then_pitch_strip_then_single_footer(self):
        layout = (SRC / "bloomscope_layout.jsfx-inc").read_text()
        self.assertIn("TIMING_STRIP_HEIGHT = 72", layout)
        self.assertIn("g_cal_row_y = g_time_y + TIME_AXIS_HEIGHT", layout)
        self.assertIn("g_midi_y = g_cal_row_y + (slider13 ? TIMING_STRIP_HEIGHT : 0)", layout)
        self.assertIn("g_status_y = gfx_h - STATUS_TEXT_MARGIN + 4", layout)
        self.assertIn("(slider13 ? TIMING_STATUS_HEIGHT : 0)", layout)
        for height in (360,420,800):
            axis = height-24-72-80-17+2
            strip = axis+17
            midi = strip+72
            footer = height-24+4
            self.assertLess(axis,strip)
            self.assertLess(strip,midi)
            self.assertEqual(footer-(midi+80),2)

    def test_supported_narrow_and_split_budgets_preserve_readability(self):
        for height in (360, 420, 800):
            for split in (False, True):
                for pitches in (0, 1, 3, 8, 16):
                    panel, midi, fit = response_layout(height, pitches, split)
                    if fit:
                        self.assertGreaterEqual(panel, 40)
                    else:
                        self.assertEqual(midi, 0)  # explicit hint, no invisible reserved strip
        self.assertTrue(response_layout(360, 3, True)[2])
        self.assertTrue(response_layout(360, 8, True)[2])
        layout = (SRC / "bloomscope_layout.jsfx-inc").read_text()
        self.assertIn("g_panels_fit = !short_notes", layout)
        self.assertIn("g_panel_h < PANEL_MIN_H", layout)
        self.assertNotIn("g_view = VIEW_STEREO", layout)

    def test_quiet_reference_independent_of_grid_and_below_floor_not_fake_line(self):
        timing = (SRC / "bloomscope_timing.jsfx-inc").read_text()
        markers = function_body(timing, "draw_calibration_markers")
        self.assertIn("g_cal_db>=slider3 ?",markers)
        layout=(SRC/"bloomscope_layout.jsfx-inc").read_text()
        self.assertIn("below Floor",function_body(layout,"landmark_legend_text"))
        self.assertIn("ev_y_of_db_p(g_cal_db,p)",markers)
        self.assertNotIn("slider9", markers)
        landmark = function_body(timing, "cal_landmark")
        self.assertIn("kind != 3 || g_cal_db >= slider3", landmark)

    def test_capture_and_midi_guides_independent_of_grid(self):
        self.assertNotIn("slider9", self.capture)
        self.assertNotIn("slider9", self.notes)
        block = self.main.split("@block\n", 1)[1].split("@gfx", 1)[0]
        self.assertNotIn("slider9", block)


if __name__ == "__main__":
    unittest.main(verbosity=2)
