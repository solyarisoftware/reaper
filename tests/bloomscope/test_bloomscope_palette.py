"""Bounded palette parser model and source contracts; not native JSFX execution."""
from pathlib import Path
import unittest

SRC = Path(__file__).resolve().parents[2] / "jsfx" / "bloomscope"


def function_body(source, name):
    """Extract an EEL2 function through the next definition/doc boundary."""
    import re
    match = re.search(rf"function {name}\([^\n]*", source)
    if not match:
        raise AssertionError(f"Missing function: {name}")
    tail = source[match.start():]
    end = re.search(r"\n(?:function |/\*\*)", tail[1:])
    return tail if end is None else tail[:end.start() + 1]
DEFAULT = {"midi": 0x80C8FF, "left": 0x8CD9B2, "right": 0xF2C261, "landmarks": 0xC4A7FF}
KEYS = (("midi", "midi="), ("left", "left="), ("right", "right="), ("landmarks", "landmarks="))

# Derived tones, mirroring PALETTE_RMS_WHITEN / PALETTE_RMS_DARKEN / PALETTE_FILL_DARKEN.
RMS_WHITEN = 0.5
RMS_DARKEN = 0.7
FILL_DARKEN = 0.42


def classify(line):
    """(key, body after the key) for a cleaned line; key is None when unknown."""
    clean = "".join(c for c in line if c not in " \t\r\n")
    for key, prefix in KEYS:
        if clean.startswith(prefix):
            return key, clean[len(prefix):]
    return None, clean


def parse_line(line):
    if len(line.encode()) > 512:
        return -2
    key, body = classify(line)
    if key is None:
        return -2
    if len(body) != 7 or body[0] != "#":
        return -1
    digits = body[1:]
    if any(c not in "0123456789abcdefABCDEF" for c in digits):
        return -1
    return int(digits, 16)


def load_palette(lines):
    rgb = dict(DEFAULT)
    for line in lines[:64]:
        key, _ = classify(line)
        if key is None:
            continue
        parsed = parse_line(line)
        if parsed >= 0:
            rgb[key] = parsed
        elif parsed == -1:
            rgb[key] = DEFAULT[key]
    return rgb


def tones(rgb):
    """The four tones one side is drawn with, from its contour colour."""
    r, g, b = ((rgb >> 16) & 255) / 255, ((rgb >> 8) & 255) / 255, (rgb & 255) / 255
    whiten = lambda t: t + (1 - t) * RMS_WHITEN
    return {
        "peak": (r, g, b),
        "rms_hi": (whiten(r), whiten(g), whiten(b)),
        "rms_lo": (r * RMS_DARKEN, g * RMS_DARKEN, b * RMS_DARKEN),
        "fill": (r * FILL_DARKEN, g * FILL_DARKEN, b * FILL_DARKEN),
    }


class PaletteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.palette = (SRC / "bloomscope_palette.jsfx-inc").read_text()
        cls.main = (SRC / "bloomscope.jsfx").read_text()
        cls.help = (SRC / "bloomscope_help.jsfx-inc").read_text()
        cls.notes = (SRC / "bloomscope_notes.jsfx-inc").read_text()
        cls.velocity = (SRC / "bloomscope_velocity.jsfx-inc").read_text()
        cls.plot = (SRC / "bloomscope_plot.jsfx-inc").read_text()

    def test_default_comments_missing_and_unknown_bindings(self):
        self.assertEqual(load_palette([]), DEFAULT)
        self.assertEqual(load_palette(["# comment", "; comment", "", "audio=#FFFFFF"]), DEFAULT)
        self.assertEqual(load_palette(["midi = #80C8FF"]), DEFAULT)
        self.assertEqual(load_palette(["midi = #FF6B6B"])["midi"], 0xFF6B6B)
        self.assertIn("PALETTE_DEFAULT_MIDI = 0x80C8FF", self.palette)
        self.assertIn("PALETTE_DEFAULT_LEFT = 0x8CD9B2", self.palette)
        self.assertIn("PALETTE_DEFAULT_RIGHT = 0xF2C261", self.palette)

    def test_independent_landmark_binding_preserves_old_files_and_invalid_fallback(self):
        legacy = load_palette(["midi=#123456", "left=#654321", "right=#112233"])
        self.assertEqual(legacy["landmarks"], 0xC4A7FF)
        changed = load_palette(["landmarks=#FF0000", "midi=#123456"])
        self.assertEqual(changed["landmarks"], 0xFF0000)
        self.assertEqual(changed["midi"], 0x123456)
        changed = load_palette(["landmarks=#FF0000", "landmarks=invalid", "left=#123456"])
        self.assertEqual(changed["landmarks"], 0xC4A7FF)
        self.assertEqual(changed["left"], 0x123456)
        self.assertIn('"landmarks=", 10', self.palette)
        self.assertIn("palette_unpack(0xFFFFFF, alpha)", self.palette)
        self.assertIn("phase == 1 ? palette_midi_rgb", self.palette)
        self.assertIn("TIMING_RELEASE_RGB = 0xB8B8B8", self.palette)
        timing = (SRC / "bloomscope_timing.jsfx-inc").read_text()
        self.assertIn("palette_landmarks", timing)
        self.assertIn("palette_midi(g_cal_selected>=0 ? 0.28 : 0.14)",self.plot)
        self.assertNotIn("palette_landmarks(0.28)",self.plot)

    def test_sides_have_their_own_key_and_do_not_touch_midi(self):
        rgb = load_palette(["left = #009E73", "right = #D55E00"])
        self.assertEqual(rgb["left"], 0x009E73)
        self.assertEqual(rgb["right"], 0xD55E00)
        self.assertEqual(rgb["midi"], DEFAULT["midi"])
        rgb = load_palette(["midi = #FF6B6B", "left = #123456"])
        self.assertEqual(rgb["midi"], 0xFF6B6B)
        self.assertEqual(rgb["right"], DEFAULT["right"])

    def test_an_invalid_value_resets_only_its_own_key(self):
        rgb = load_palette(["midi = #FF6B6B", "left = #009E73", "left = #FFF"])
        self.assertEqual(rgb["midi"], 0xFF6B6B)
        self.assertEqual(rgb["left"], DEFAULT["left"])
        rgb = load_palette(["right = #000000", "right = #80C8FFgarbage"])
        self.assertEqual(rgb["right"], DEFAULT["right"])

    def test_exact_hex_rgb_and_whitespace(self):
        for key, prefix in KEYS:
            for value in (0, 1, 0x123456, 0x80C8FF, 0xABCDEF, 0xFFFFFF):
                self.assertEqual(parse_line(f"{key} = #{value:06X}"), value)
                self.assertEqual(parse_line(f"\t{key}\t= #{value:06x}\r\n"), value)
                self.assertEqual(load_palette([f"{key}=#{value:06X}\n"])[key], value)

    def test_invalid_values_fall_back_without_partial_hex_acceptance(self):
        for value in ("", "#", "#FFF", "#1234567", "#GGGGGG", "#12_456", "80C8FF",
                      "0x80C8FF", "#80C8FF;comment", "#80C8FFgarbage"):
            for key, _ in KEYS:
                self.assertEqual(parse_line(key + "=" + value), -1)
                self.assertEqual(load_palette([f"{key}=#000001", key + "=" + value])[key],
                                 DEFAULT[key])

    def test_last_binding_wins_and_unknown_lines_do_not_reset(self):
        self.assertEqual(load_palette(["midi=#123456", "other=#FFFFFF"])["midi"], 0x123456)
        self.assertEqual(load_palette(["midi=invalid", "midi=#ABCDEF"])["midi"], 0xABCDEF)
        self.assertEqual(load_palette(["left=#123456", "left=#ABCDEF"])["left"], 0xABCDEF)

    def test_bounded_lines_and_lengths(self):
        self.assertEqual(load_palette(["# ignored"] * 64 + ["midi=#000000"]), DEFAULT)
        self.assertEqual(parse_line("midi=#123456" + " " * 501), -2)
        self.assertIn("lines < PALETTE_MAX_LINES", self.palette)
        self.assertIn("n <= PALETTE_MAX_LINE", self.palette)
        self.assertIn("PALETTE_MAX_LINES = 64", self.palette)
        self.assertIn("PALETTE_MAX_LINE = 512", self.palette)

    def test_rgb_extraction_preserves_requested_opacity(self):
        for rgb in (0, DEFAULT["midi"], 0x123456, 0xFFFFFF):
            channels = ((rgb >> 16 & 255) / 255, (rgb >> 8 & 255) / 255, (rgb & 255) / 255)
            self.assertTrue(all(0 <= c <= 1 for c in channels))
            self.assertEqual(round(channels[0] * 255) * 65536 +
                             round(channels[1] * 255) * 256 + round(channels[2] * 255), rgb)
        self.assertIn("gfx_a = alpha", self.palette)
        self.assertIn("((rgb >> 16) & 255) / 255", self.palette)
        self.assertIn("palette_unpack(palette_midi_rgb, alpha)", self.palette.replace("\n", " "))
        self.assertIn("palette_side(palette_left_rgb, tier)", self.palette.replace("\n", " "))
        self.assertIn("palette_side(palette_right_rgb, tier)", self.palette.replace("\n", " "))

    def test_derived_tones_follow_one_contour_colour_per_side(self):
        for name in ("left", "right"):
            t = tones(DEFAULT[name])
            for channel in range(3):
                self.assertLessEqual(t["peak"][channel], t["rms_hi"][channel])
                self.assertGreaterEqual(t["peak"][channel], t["rms_lo"][channel])
                self.assertGreaterEqual(t["rms_lo"][channel], t["fill"][channel])
            self.assertEqual(t["peak"], tones(DEFAULT[name])["peak"])
        for constant in ("PALETTE_RMS_WHITEN = 0.5", "PALETTE_RMS_DARKEN = 0.7",
                         "PALETTE_FILL_DARKEN = 0.42"):
            self.assertIn(constant, self.palette)
        for tier in ("PALETTE_PEAK", "PALETTE_RMS_HI", "PALETTE_RMS_LO", "PALETTE_FILL"):
            self.assertIn(tier, self.palette)
        self.assertIn("tier == PALETTE_RMS_HI ?", self.palette)
        self.assertIn("tier == PALETTE_RMS_LO ?", self.palette)
        self.assertIn("tier == PALETTE_FILL ?", self.palette)

    def test_derived_defaults_stay_close_to_the_published_look(self):
        """The migration to derived tones must not repaint the plot."""
        published = {
            "left": {"rms_hi": (0.75, 0.92, 0.82), "rms_lo": (0.38, 0.62, 0.52),
                     "fill": (0.16, 0.36, 0.32)},
            "right": {"rms_hi": (0.98, 0.88, 0.66), "rms_lo": (0.68, 0.54, 0.27),
                      "fill": (0.40, 0.30, 0.14)},
        }
        for side, tiers in published.items():
            derived = tones(DEFAULT[side])
            for tier, expected in tiers.items():
                for got, want in zip(derived[tier], expected):
                    self.assertLessEqual(abs(got - want), 0.08,
                                         f"{side} {tier}: {derived[tier]} vs {expected}")

    def test_plot_draws_every_tone_through_the_palette(self):
        for literal in ("0.55, 0.85, 0.70", "0.95, 0.76, 0.38", "0.16, 0.36, 0.32",
                        "0.40, 0.30, 0.14", "0.75, 0.92, 0.82", "0.98, 0.88, 0.66",
                        "0.38, 0.62, 0.52", "0.68, 0.54, 0.27"):
            self.assertNotIn(literal, self.plot)
        # Overlay: two contours per side, darker rms, and labels in the side colour.
        overlay = self.plot.split("g_view == VIEW_OVERLAY ? (", 1)[1].split(
            ") : g_view == VIEW_SPLIT ? (", 1)[0]
        self.assertIn("palette_left(PALETTE_PEAK);", overlay)
        self.assertIn("palette_right(PALETTE_RMS_LO);", overlay)
        self.assertEqual(overlay.count("line_series(0, pal_r, pal_g, pal_b"), 4)
        self.assertEqual(overlay.count("line_series(0, pal_r, pal_g, pal_b, 1, 1)"), 2)
        self.assertEqual(overlay.count("line_series(0, pal_r, pal_g, pal_b, 0, 0)"), 2)
        self.assertNotIn("fill_peak", overlay)
        self.assertIn("draw_overlay_legend(show_peak, show_rms);", overlay)
        # Split and Stereo: fill, peak, rms — one palette call per tone.
        for view in (") : g_view == VIEW_SPLIT ? (", ") : (\n      // Stereo"):
            block = self.plot.split(view, 1)[1]
            self.assertIn("palette_left(PALETTE_FILL);", block)
            self.assertIn("fill_peak(0, pal_r, pal_g, pal_b, 0.55)", block)
            self.assertIn("palette_left(PALETTE_RMS_HI);", block)
        split = self.plot.split(") : g_view == VIEW_SPLIT ? (", 1)[1].split(
            ") : (\n      // Stereo", 1)[0]
        self.assertIn("palette_right(PALETTE_FILL);", split)
        self.assertIn("palette_right(PALETTE_RMS_HI);", split)
        self.assertIn("fill_peak(1, pal_r, pal_g, pal_b, 0.55)", split)

    def test_user_file_is_not_installed_or_written_by_plugin(self):
        provides = self.main.split("// @provides", 1)[1].split("// @changelog", 1)[0]
        self.assertNotIn("colors.txt", provides)
        self.assertIn('file_open("bloomscope/colors.txt")', self.palette)
        self.assertIn("file_close(handle)", self.palette)
        self.assertIn("handle >= 0 ?", self.palette)
        self.assertNotIn("file_var(", self.palette)
        self.assertNotIn("file_mem(", self.palette)

    def test_first_gui_frame_and_explicit_reload_only(self):
        init = self.palette.split("function palette_hex_digit", 1)[0]
        self.assertIn("palette_loaded = 0", init)
        self.assertNotIn("file_open(", init)
        audio = self.main.split("@block", 1)[1].split("@gfx 900 420", 1)[0]
        self.assertNotIn("palette_load();", audio)
        gfx = self.main.split("@gfx 900 420", 1)[1]
        self.assertIn("!palette_loaded ? palette_load();", gfx)
        self.assertIn(">Colors|<Reload colors", self.help)
        self.assertIn("choice == 38 ? palette_load()", self.help)
        self.assertIn("palette_loaded = 1", self.palette)

    def test_reload_cannot_clear_or_recompile_capture(self):
        for forbidden in ("capture_reset(", "midi_reset(", "slider8", "gmem[", "mem[",
                          "atomic_add(", "TrackFX_SetOffline", "midirecv(", "midisend("):
            self.assertNotIn(forbidden, self.palette)

    def test_documentation_covers_color_setup_and_linked_details(self):
        readme = " ".join((SRC / "README.md").read_text().split())
        reference = " ".join((SRC / "docs" / "measurement-reference.md").read_text().split())
        for text in ("#80C8FF", "#8CD9B2", "#F2C261", "<resource>/Data/bloomscope/colors.txt",
                     "Reload colors", "not shipped or overwritten by ReaPack",
                     "not saved in a project/preset", "without recompiling or clearing history",
                     "docs/measurement-reference.md#color-file-details"):
            self.assertIn(text, readme)
        for text in ("inline comments", "0 and 127 have labels",
                     "| peak | the value you write |", "| fill | × 0.42 |",
                     "legacy `landmarks` binding"):
            self.assertIn(text, reference)

    def test_dependency_order_and_all_midi_graphics_share_palette(self):
        self.assertIn("//   bloomscope_palette.jsfx-inc", self.main)
        self.assertLess(self.main.index("import bloomscope_palette.jsfx-inc"),
                        self.main.index("import bloomscope_notes.jsfx-inc"))
        self.assertLess(self.main.index("import bloomscope_palette.jsfx-inc"),
                        self.main.index("import bloomscope_plot.jsfx-inc"))
        for function, next_function in (("note_colour", "event_colour"),
                                        ("event_colour", "note_row_bar")):
            text = self.notes.split(f"function {function}(", 1)[1].split(
                f"function {next_function}(", 1)[0]
            self.assertIn("palette_midi(alpha)", text)
        axis = self.velocity.split("function draw_velocity_axis()", 1)[1]
        self.assertIn("palette_midi(1)", axis)
        for source in (self.notes, self.velocity):
            self.assertIn("event_colour", source)
        for name in ("bloomscope_capture.jsfx-inc", "bloomscope_midi.jsfx-inc"):
            self.assertNotIn("palette_", (SRC / name).read_text())


if __name__ == "__main__":
    unittest.main(verbosity=2)


class OverlayLegendTest(unittest.TestCase):
    """The Overlay legend names the colours instead of leaving a code to be read."""

    @classmethod
    def setUpClass(cls):
        cls.plot = (SRC / "bloomscope_plot.jsfx-inc").read_text()

    def test_stereo_and_split_legends_name_linked_and_channel_series(self):
        legend=function_body(self.plot,"draw_channel_legend")
        for label in ('"Linked Peak"','"Linked RMS"','"Left Peak"','"Left RMS"','"Right Peak"','"Right RMS"'):
            self.assertIn(label,legend)
        self.assertIn("PALETTE_RMS_HI",legend)
        self.assertIn("show_peak ?",legend)
        self.assertIn("show_rms ?",legend)
        draw=function_body(self.plot,"draw_plot")
        self.assertIn("draw_channel_legend(0,show_peak,show_rms)",draw)
        self.assertIn("draw_channel_legend(1,show_peak,show_rms)",draw)
        self.assertNotIn("draw_panel_label(",draw)

    def test_channel_legend_wraps_instead_of_clipping_labels(self):
        legend=function_body(self.plot,"draw_channel_legend")
        self.assertIn("max(wp,wr)<=g_plot_w-12",legend)
        self.assertIn("total>g_plot_w-12",legend)
        self.assertIn("y+=PLOT_LEGEND_FONT+4",legend)

    def test_legend_lists_the_series_it_draws(self):
        legend = function_body(self.plot, "draw_overlay_legend")
        for name in ('"Left Peak"', '"Left RMS"', '"Right Peak"', '"Right RMS"'):
            self.assertIn(name, legend)
        # Only what is visible: the keys follow the detector, not the palette size.
        self.assertIn('row_l += legend_key(0, 0, 1, 0, PALETTE_PEAK, "Left Peak")', legend)
        self.assertIn('row_r += legend_key(0, 0, 1, 1, PALETTE_PEAK, "Right Peak")', legend)
        self.assertIn("keys = (show_peak ? 1 : 0) + (show_rms ? 1 : 0);", legend)

    def test_legend_key_mirrors_the_plot_weight_and_colour(self):
        key = function_body(self.plot, "legend_key")
        self.assertIn("side ? palette_right(series) : palette_left(series);", key)
        self.assertIn("gfx_r = r; gfx_g = g; gfx_b = b; gfx_a = 1;", key)
        # A peak line is two pixels thick on the plot, an rms line one: the key
        # looks like the thing it describes.
        self.assertIn("series == PALETTE_PEAK ? 2 : 1", key)
        # A legend is read, not guessed at: the size is a named constant, not a literal.
        self.assertIn('gfx_setfont(1, "Arial", PLOT_LEGEND_FONT);', key)
        self.assertNotIn('gfx_setfont(1, "Arial", 11);', key)
        # The advance comes from the measured text, never from a guessed offset.
        self.assertIn("gfx_measurestr(name, w, th);", key)
        self.assertIn("17 + w;", key)

    def test_legend_folds_and_steps_aside_before_it_overflows(self):
        legend = function_body(self.plot, "draw_overlay_legend")
        self.assertIn("one_row = (row_l + row_r - gapx) <= g_plot_w - 12;", legend)
        self.assertIn("keys > 0 && (max(row_l, row_r) - gapx) <= g_plot_w - 12 ? (", legend)
        # Two rows means the right keys go one line down, back at the left margin.
        self.assertIn("x = g_plot_x + 6; y += g_legend_row_height;", legend)
        # The initials are gone.
        self.assertNotIn('gfx_drawstr("L")', self.plot)
        self.assertNotIn('gfx_drawstr("R")', self.plot)
