"""Selection-fill/median/pixel source contracts and models, not native graphics."""
from pathlib import Path
import math
import unittest

SRC = Path(__file__).resolve().parents[2] / "bloomscope"


def raster_x(x):
    return math.floor(x + 0.5)


def response_interval(onset, quiet, state, now, window, *, visible=True, valid=True):
    """Only observed onset→quiet, or onset→captured now for an active response."""
    if not visible or not valid or onset is None:
        return None
    if quiet is None and state != 0:
        return None
    finish = now if quiet is None else quiet
    if finish < now - window or onset > now or finish < onset:
        return None
    return max(now - window, onset), min(now, finish)


def median_pair(value, median, metric):
    if value < 0 and median is None:
        return "Not measured"
    if value < 0:
        # The trial has no value yet, the batch does: quote it behind an em dash.
        if metric == 2 and median >= 1000:
            return f"— ({median / 1000:.2f}) s"
        return f"— (+{median:.1f}) ms" if metric < 2 else f"— ({median:.1f}) ms"
    if median is None:
        return f"{value:.1f} ms"
    if metric == 2 and max(value, median) >= 1000:
        return f"{value / 1000:.2f} ({median / 1000:.2f}) s"
    sign = "+" if metric < 2 else ""
    return f"{sign}{value:.1f} ({sign}{median:.1f}) ms"


class SelectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main = (SRC / "bloomscope.jsfx").read_text()
        cls.plot = (SRC / "bloomscope_plot.jsfx-inc").read_text()
        cls.timing = (SRC / "bloomscope_timing.jsfx-inc").read_text()
        cls.notes = (SRC / "bloomscope_notes.jsfx-inc").read_text()

    def test_guide_and_arrow_share_exact_pixel_for_fractional_times(self):
        guide = self.notes.split("function draw_guide_line(", 1)[1].split("function draw_note_guide(", 1)[0]
        arrow = self.notes.split("function draw_note_arrow(", 1)[1].split("function draw_guide_line(", 1)[0]
        self.assertIn("x = floor(x + 0.5)", guide)
        self.assertIn("cx = floor(x + 0.5)", arrow)
        for x in (0, 46, 46.1, 46.49, 46.5, 46.9, 1337.6, 1785):
            self.assertEqual(raster_x(x), math.floor(x + 0.5))
        self.assertEqual(raster_x(1337.6), 1338)

    def test_landmarks_share_midi_palette_without_renaming_quiet(self):
        markers = self.timing.split("function draw_calibration_markers(", 1)[1].split("function timing_hover_content(", 1)[0]
        badge = self.timing.split("function landmark_badge(", 1)[1].split(
            "function draw_calibration_markers(", 1)[0]
        self.assertIn("palette_midi(emphasis ? 1 : 0.8)", markers)
        self.assertIn('kind == 0 ? "O" : kind == 1 ? "P" : "Q"', badge)
        self.assertIn("gfx_circle(g_cal_mark_x", markers)          # the dot on the point
        self.assertIn("landmark_badge(g_cal_mark_x, g_cal_mark_y, p, i", markers)
        self.assertIn("not digital zero or a MIDI note-off", self.timing)

    def test_landmark_badge_is_outlined_and_stays_inside_the_plot(self):
        """Dark outline, MIDI fill, dark letter: readable over any trace."""
        badge = self.timing.split("function landmark_badge(", 1)[1].split(
            "function draw_calibration_markers(", 1)[0]
        order = ["gfx_rect(bx - 1, by - 1, bw + 2, bh + 2)",
                 "palette_midi(bright)",
                 "gfx_rect(bx, by, bw, bh)",
                 "gfx_drawstr(#mark_letter)"]
        positions = [badge.index(text) for text in order]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(badge.count("gfx_r = 0.04; gfx_g = 0.05; gfx_b = 0.07"), 2)
        # Clamped to the plot, and moved below the point when there is no room above.
        self.assertIn("bx + bw > right ? bx = right - bw", badge)
        self.assertIn("by < top ? by = y + 6", badge)
        self.assertIn("by + bh > bottom ? by = bottom - bh", badge)
        self.assertIn("bw = tw + 8", badge)
        self.assertIn("bh = max(14, ceil(th) + 4)", badge)
        # The old 13 px letter beside a 1 px ring is gone.
        self.assertNotIn("gfx_circle(g_cal_mark_x, g_cal_mark_y, emphasis ? 4 : 3", self.timing)
        self.assertNotIn("gfx_x = min(g_plot_x + g_plot_w - 12", self.timing)

    def test_complete_response_uses_audio_onset_and_quiet_not_midi_gate(self):
        self.assertEqual(response_interval(2.02, 4.6, 1, 5, 5), (2.02, 4.6))
        fill = self.timing.split("function prepare_response_fill(", 1)[1].split("function draw_timing_row(", 1)[0]
        self.assertIn("start = cal_snap_field(k, 5)", fill)
        self.assertIn("cal_snap_field(k, 7) : snap_now_t", fill)
        self.assertNotIn("cal_snap_field(k, 21)", fill)  # lastOn is not last observed audio

    def test_active_response_stops_at_captured_now_without_false_quiet(self):
        self.assertEqual(response_interval(2.02, None, 0, 5, 5), (2.02, 5))
        self.assertIsNone(response_interval(2.02, None, 2, 5, 5))

    def test_excluded_unseen_and_out_of_view_trials_cannot_fill(self):
        for kwargs in ({"valid": False}, {"visible": False}):
            self.assertIsNone(response_interval(2, 4, 1, 5, 5, **kwargs))
        self.assertIsNone(response_interval(None, 4, 1, 5, 5))
        self.assertIsNone(response_interval(6, 7, 1, 5, 5))
        self.assertIsNone(response_interval(0, 1, 1, 5, 3))
        self.assertIsNone(response_interval(4, 3, 1, 5, 5))

    def test_readme_documents_how_the_highlight_is_chosen_and_shaded(self):
        """The published rule must not drift from the code it describes."""
        readme = (SRC / "README.md").read_text()
        self.assertIn("### How a response is highlighted", readme)
        for text in ("**1 — Which response.**", "**2 — Whether the fill appears.**",
                     "**3 — How it is painted.**", "alpha **0.28**", "decreasing by **0.25**",
                     "about **0.03** at the panel floor", "before the contours",
                     "a hovered response wins, otherwise the newest visible one",
                     "a pinned response is released when it leaves the visible window",
                     "never given a fabricated end"):
            self.assertIn(text, readme)
        # The numbers the README promises are the ones the source uses.
        fill = self.plot.split("function fill_audio_column(", 1)[1].split("function fill_audio_series(", 1)[0]
        self.assertIn("palette_midi(0.28)", fill)
        self.assertIn("FILL_FADE = 0.25;", self.plot)
        self.assertIn("FILL_FADE / span", fill)

    def test_window_clips_fill_without_extending_response(self):
        self.assertEqual(response_interval(0, 4, 1, 5, 3), (2, 4))
        self.assertEqual(response_interval(2, 8, 1, 5, 3), (2, 5))

    def test_current_snapshot_selection_is_resolved_before_audio_paint(self):
        frame = self.main.split("frame_epoch = atomic_get(cap_lifecycle_epoch)", 1)[1]
        for first, second in (("snapshot_midi()", "snapshot_calibration()"),
                              ("snapshot_calibration()", "atomic_get(cap_lifecycle_epoch) != frame_epoch"),
                              ("prepare_note_hover();", "timing_mouse(cal_frame_ok, frame_ok);"),
                              ("timing_mouse(cal_frame_ok, frame_ok);", "prepare_response_fill(cal_frame_ok, frame_ok);"),
                              ("prepare_response_fill(cal_frame_ok, frame_ok);", "draw_plot();")):
            self.assertLess(frame.index(first), frame.index(second))
        self.assertEqual(frame.count("timing_mouse(cal_frame_ok, frame_ok);"), 1)
        self.assertIn("mem[MEM_CAL_VISIBLE + k]", self.timing)
        self.assertIn("ready && frame_ready && slider13", self.timing)
        self.assertIn("g_cal_row_data", self.timing)

    def test_fill_is_clipped_gradient_under_original_contours(self):
        fill = self.plot.split("function fill_audio_column(", 1)[1].split("function fill_audio_series(", 1)[0]
        self.assertIn("x >= g_response_fill_left && x <= g_response_fill_right", fill)
        self.assertIn("palette_midi(0.28)", fill)
        self.assertIn("!selected_only", fill)
        # One shading mode for both fills: the audio area is no longer a solid
        # rect, it loses FILL_FADE alpha from the curve down to the panel floor.
        self.assertIn("FILL_FADE = 0.25;", self.plot)
        self.assertEqual(fill.count("gfx_gradrect"), 2)
        self.assertNotIn("gfx_rect", fill)
        self.assertEqual(fill.count("-FILL_FADE / span"), 2)
        fade = 0.25
        for span in (1, 40, 100, 700):
            selected = [0.28 - fade * i / span for i in range(span)]
            self.assertTrue(all(0.03 <= a <= 0.28 for a in selected))
            self.assertGreaterEqual(selected[0], selected[-1])
            audio = [0.55 - fade * i / span for i in range(span)]
            self.assertTrue(all(0.30 <= a <= 0.55 for a in audio))
            self.assertGreaterEqual(audio[0], audio[-1])
        series = self.plot.split("function fill_audio_series(", 1)[1].split("function fill_peak(", 1)[0]
        self.assertIn("mem[MEM_COLS_BRK + c] == 0", series)

    def test_overlay_uses_one_linked_fill_and_keeps_lr_contours(self):
        overlay = self.plot.split("    g_view == VIEW_OVERLAY ? (", 1)[1].split("    ) : g_view == VIEW_SPLIT ? (", 1)[0]
        self.assertIn("aggregate(0); fill_selected_response(0, show_peak)", overlay)
        self.assertLess(overlay.index("fill_selected_response"), overlay.index("line_series"))
        # Each side keeps its own contour colour, resolved from the palette.
        self.assertIn("palette_left(PALETTE_PEAK);", overlay)
        self.assertIn("palette_right(PALETTE_PEAK);", overlay)
        self.assertEqual(overlay.count("line_series(0, pal_r, pal_g, pal_b"), 4)
        self.assertIn("!show_peak ? fill_selected_response(1, 0)", self.plot)
        self.assertIn("MEM_COLS_RMS + c", self.plot)

    def test_fill_adds_no_capture_write_or_memory_allocation(self):
        fill = self.timing.split("function prepare_response_fill(", 1)[1].split("function draw_timing_row(", 1)[0]
        for forbidden in ("cal_put(", "midirecv(", "midisend(", "capture_reset(", "cal_reset_data(", "atomic_add(", "gmem[", "MEM_CAL_END ="):
            self.assertNotIn(forbidden, fill)

    def test_pair_uses_eligible_median_and_one_shared_unit(self):
        self.assertEqual(median_pair(6.8, 10.8, 0), "+6.8 (+10.8) ms")
        self.assertEqual(median_pair(497.5, 300, 1), "+497.5 (+300.0) ms")
        self.assertEqual(median_pair(2290, 1900, 2), "2.29 (1.90) s")
        self.assertEqual(median_pair(500, 1500, 2), "0.50 (1.50) s")
        self.assertEqual(median_pair(600, 750, 3), "600.0 (750.0) ms")
        pair = self.timing.split("function timing_add_median(", 1)[1].split("function timing_midi_value(", 1)[0]
        self.assertIn("n > 0 && median >= 0", pair)
        self.assertIn("MEM_CAL_STATS + metric * 4 + 1", pair)
        self.assertIn("max(value, median) >= 1000", pair)
        # A missing current value still quotes the batch median, marked.
        self.assertIn('"— (%.2f) s"', pair)
        self.assertIn('"— (+%.1f) ms"', pair)

    def test_missing_values_never_become_zero_or_fake_medians(self):
        self.assertEqual(median_pair(-1, None, 0), "Not measured")
        self.assertEqual(median_pair(6.8, None, 0), "6.8 ms")
        # Missing current value, available batch median: quoted and marked.
        self.assertEqual(median_pair(-1, 10.8, 0), "— (+10.8) ms")
        self.assertEqual(median_pair(-1, 1900, 2), "— (1.90) s")
        self.assertIn("compact && value < 0", self.timing)
        self.assertIn('"Waiting..."', self.timing)
        self.assertIn("Batch median unavailable", self.timing)

    def test_value_colour_and_normal_font_do_not_clip_numeric_fields(self):
        numeric = self.timing.split("function timing_midi_value(", 1)[1].split("function timing_metric_reference(", 1)[0]
        self.assertIn('gfx_setfont(1, "Arial", size, 0)', numeric)
        self.assertIn("palette_midi(1)", numeric)
        self.assertIn("w <= width", numeric)
        self.assertNotIn("strcpy_substr", numeric)
        self.assertIn('gfx_setfont(1, "Arial", STATUS_FONT, 0)', self.plot)
        self.assertIn("timing_midi_value(#timing_value, x + w", self.timing)
        self.assertIn("timing_text(#timing_label_space", self.timing)
        self.assertIn("x + w <= right", self.timing)

    def test_no_fixed_details_button_but_overflow_response_remains(self):
        row = self.timing.split("function timing_row_layout(", 1)[1].split("function timing_popup_layout(", 1)[0]
        self.assertNotIn("timing_row_field(7,", row)
        self.assertNotIn("g_cal_details_x", self.timing)
        self.assertNotIn("g_cal_details_w", self.timing)
        self.assertIn("right = gfx_w - PLOT_RIGHT", row)
        self.assertIn("g_cal_row_overflow ? (", row)
        self.assertIn("timing_row_field(8, right + CAL_ROW_GAP", row)
        self.assertIn("slider13 && g_cal_row_hover == 8", self.timing)
        self.assertIn("g_cal_more_x = x", self.timing)
        self.assertNotIn("g_cal_row_hover == 7", self.timing)

    def test_statistics_popup_removed_but_information_remains_in_tooltips(self):
        self.assertNotIn("Batch & detection", self.timing)
        self.assertNotIn("g_cal_popup_tab", self.timing)
        self.assertIn("function draw_timing_popup(", self.timing)
        self.assertIn("Batch median:", self.timing)
        self.assertIn("valid trials; range", self.timing)
        self.assertIn("median, not arithmetic mean", self.timing)
        self.assertIn("early-peak search", self.timing)
        self.assertIn("MIDI events lost", self.timing)
        self.assertIn("g_cal_popup_scroll - wd / 120 * 40", self.timing)


if __name__ == "__main__":
    unittest.main(verbosity=2)
