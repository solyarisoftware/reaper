"""Bounded palette parser model and source contracts; not native JSFX execution."""
from pathlib import Path
import unittest

SRC = Path(__file__).resolve().parents[2] / "bloomscope"
DEFAULT = 0x80C8FF


def parse_line(line):
    if len(line.encode()) > 512:
        return -2
    clean = "".join(c for c in line if c not in " \t\r\n")
    if not clean.startswith("midi="):
        return -2
    if len(clean) != 12 or clean[5] != "#":
        return -1
    digits = clean[6:]
    if any(c not in "0123456789abcdefABCDEF" for c in digits):
        return -1
    return int(digits, 16)


def load_palette(lines):
    rgb = DEFAULT
    for line in lines[:64]:
        parsed = parse_line(line)
        if parsed >= 0:
            rgb = parsed
        elif parsed == -1:
            rgb = DEFAULT
    return rgb


class PaletteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.palette = (SRC / "bloomscope_palette.jsfx-inc").read_text()
        cls.main = (SRC / "bloomscope.jsfx").read_text()
        cls.help = (SRC / "bloomscope_help.jsfx-inc").read_text()
        cls.notes = (SRC / "bloomscope_notes.jsfx-inc").read_text()
        cls.velocity = (SRC / "bloomscope_velocity.jsfx-inc").read_text()

    def test_default_comments_missing_and_unknown_bindings(self):
        self.assertEqual(load_palette([]), DEFAULT)
        self.assertEqual(load_palette(["# comment", "; comment", "", "audio=#FFFFFF"]), DEFAULT)
        self.assertEqual(load_palette(["midi = #80C8FF"]), DEFAULT)
        self.assertEqual(load_palette(["midi = #FF6B6B"]), 0xFF6B6B)
        self.assertIn("PALETTE_DEFAULT_MIDI = 0x80C8FF", self.palette)

    def test_exact_hex_rgb_and_whitespace(self):
        for value in (0, 1, 0x123456, 0x80C8FF, DEFAULT, 0xABCDEF, 0xFFFFFF):
            self.assertEqual(parse_line(f"midi = #{value:06X}"), value)
            self.assertEqual(parse_line(f"\tmidi\t= #{value:06x}\r\n"), value)
        self.assertEqual(load_palette(["midi=#80C8FF\n"]), 0x80C8FF)

    def test_invalid_values_fall_back_without_partial_hex_acceptance(self):
        for value in ("", "#", "#FFF", "#1234567", "#GGGGGG", "#12_456", "80C8FF",
                      "0x80C8FF", "#80C8FF;comment", "#80C8FFgarbage"):
            self.assertEqual(parse_line("midi=" + value), -1)
            self.assertEqual(load_palette(["midi=#000000", "midi=" + value]), DEFAULT)

    def test_last_binding_wins_and_unknown_lines_do_not_reset(self):
        self.assertEqual(load_palette(["midi=#123456", "other=#FFFFFF"]), 0x123456)
        self.assertEqual(load_palette(["midi=invalid", "midi=#ABCDEF"]), 0xABCDEF)
        self.assertEqual(load_palette(["midi=#123456", "midi=#ABCDEF"]), 0xABCDEF)

    def test_bounded_lines_and_lengths(self):
        self.assertEqual(load_palette(["# ignored"] * 64 + ["midi=#000000"]), DEFAULT)
        self.assertEqual(parse_line("midi=#123456" + " " * 501), -2)
        self.assertIn("lines < PALETTE_MAX_LINES", self.palette)
        self.assertIn("n <= PALETTE_MAX_LINE", self.palette)
        self.assertIn("PALETTE_MAX_LINES = 64", self.palette)
        self.assertIn("PALETTE_MAX_LINE = 512", self.palette)

    def test_rgb_extraction_preserves_requested_opacity(self):
        for rgb in (0, DEFAULT, 0x123456, 0xFFFFFF):
            channels = ((rgb >> 16 & 255) / 255, (rgb >> 8 & 255) / 255, (rgb & 255) / 255)
            self.assertTrue(all(0 <= c <= 1 for c in channels))
            self.assertEqual(round(channels[0] * 255) * 65536 +
                             round(channels[1] * 255) * 256 + round(channels[2] * 255), rgb)
        self.assertIn("gfx_a = alpha", self.palette)
        self.assertIn("((palette_midi_rgb >> 16) & 255) / 255", self.palette)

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
        self.assertIn("choice == 11 ? palette_load()", self.help)
        self.assertIn("palette_loaded = 1", self.palette)

    def test_reload_cannot_clear_or_recompile_capture(self):
        for forbidden in ("capture_reset(", "midi_reset(", "slider8", "gmem[", "mem[",
                          "atomic_add(", "TrackFX_SetOffline", "midirecv(", "midisend("):
            self.assertNotIn(forbidden, self.palette)

    def test_readme_documents_default_override_and_reload_scope(self):
        readme = (SRC / "README.md").read_text()
        for text in ("#80C8FF", "<resource>/Data/bloomscope/colors.txt", "Reload colors",
                     "not shipped or overwritten by ReaPack", "not saved in a project/preset",
                     "inline comments", "no recompile, history reset", "0 and 127 have labels"):
            self.assertIn(text, readme)

    def test_dependency_order_and_all_midi_graphics_share_palette(self):
        self.assertIn("//   bloomscope_palette.jsfx-inc", self.main)
        self.assertLess(self.main.index("import bloomscope_palette.jsfx-inc"),
                        self.main.index("import bloomscope_notes.jsfx-inc"))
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
