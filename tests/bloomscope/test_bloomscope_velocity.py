"""Velocity gate geometry model and actual-source contracts, not a JSFX host test."""
from pathlib import Path
import unittest

SRC = Path(__file__).resolve().parents[2] / "bloomscope"


def velocity_y(value, top, height):
    return top + height * (1 - min(127, max(0, value)) / 127)


def gate_geometry(on, end, state, has_on, velocity, now, window, left, width, panels):
    """Mirror snapshot clipping: 0=open, 1=received off, 2=truncated capture."""
    received_off = state == 1 and end <= now
    end = now if state == 0 else min(end, now)
    start = now - window
    if not has_on or on > now or end < start:
        return []
    x1 = left + max(0, on - start) * width / window
    x2 = left + min(window, end - start) * width / window
    return [(x1, x2, velocity_y(velocity, top, height),
             on >= start, received_off)
            for top, height in panels]


class VelocityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main = (SRC / "bloomscope.jsfx").read_text()
        cls.module = (SRC / "bloomscope_velocity.jsfx-inc").read_text()
        cls.layout = (SRC / "bloomscope_layout.jsfx-inc").read_text()
        cls.notes = (SRC / "bloomscope_notes.jsfx-inc").read_text()
        cls.help = (SRC / "bloomscope_help.jsfx-inc").read_text()

    def test_independent_linear_axis_and_boundaries(self):
        for top, height in ((38, 40), (38, 200), (244, 200)):
            self.assertEqual(velocity_y(0, top, height), top + height)
            self.assertEqual(velocity_y(127, top, height), top)
            self.assertEqual(velocity_y(-1, top, height), top + height)
            self.assertEqual(velocity_y(128, top, height), top)
            for value in range(1, 127):
                self.assertGreater(velocity_y(value, top, height), top)
                self.assertLess(velocity_y(value, top, height), top + height)
        transform = self.module.split("function velocity_y(", 1)[1].split("function velocity_stem(", 1)[0]
        self.assertNotIn("slider3", transform)
        self.assertNotIn("log(", transform)
        self.assertIn("/ 127", transform)

    def test_split_repeats_same_normalized_velocity(self):
        panels = ((38, 150), (194, 150))
        gates = gate_geometry(2, 4, 1, True, 90, 5, 5, 46, 800, panels)
        self.assertEqual(len(gates), 2)
        self.assertAlmostEqual(gates[0][2] - 38, gates[1][2] - 194)
        self.assertEqual(gates[0][:2], gates[1][:2])

    def test_open_gate_ends_at_snapshot_without_false_off(self):
        gate = gate_geometry(2, 0, 0, True, 64, 5, 5, 46, 800, [(38, 200)])[0]
        self.assertEqual(gate[:2], (366, 846))
        self.assertTrue(gate[3])
        self.assertFalse(gate[4])

    def test_future_off_is_clipped_without_an_invented_descent(self):
        gate = gate_geometry(2, 7, 1, True, 64, 5, 5, 46, 800, [(38, 200)])[0]
        self.assertEqual(gate[1], 846)
        self.assertFalse(gate[4])

    def test_truncated_gate_has_no_received_off(self):
        gate = gate_geometry(2, 3, 2, True, 64, 5, 5, 46, 800, [(38, 200)])[0]
        self.assertEqual(gate[1], 526)
        self.assertFalse(gate[4])

    def test_left_clipped_gate_has_no_false_on(self):
        gate = gate_geometry(0, 4, 1, True, 64, 5, 3, 46, 600, [(38, 200)])[0]
        self.assertEqual(gate[:2], (46, 446))
        self.assertFalse(gate[3])
        self.assertTrue(gate[4])

    def test_unmatched_off_and_future_on_have_no_invented_velocity(self):
        for on, has_on in ((2, False), (6, True)):
            self.assertEqual(gate_geometry(on, 7, 1, has_on, 64, 5, 5,
                                           46, 800, [(38, 200)]), [])

    def test_chord_velocities_are_independent_not_summed(self):
        gates = [gate_geometry(2, 4, 1, True, v, 5, 5, 46, 800, [(38, 200)])[0]
                 for v in (60, 64, 67)]
        self.assertEqual(len({g[2] for g in gates}), 3)
        self.assertEqual(len({g[:2] for g in gates}), 1)

    def test_appended_opt_in_and_conditional_gutter(self):
        self.assertIn("slider12:0<0,1,1{Timing,Velocity gate}>-MIDI display", self.main)
        self.assertIn("g_velocity_active = slider12 == 1 && slider10 > 0 && g_midi_visible > 0", self.layout)
        self.assertIn("g_velocity_active ? VELOCITY_RIGHT : PLOT_RIGHT", self.layout)
        self.assertIn("MIDI: Timing|%sMIDI: Velocity gate", self.help)
        self.assertIn("choice > 0 && choice <= 3", self.help)
        self.assertIn("choice >= 4 && choice <= 5", self.help)
        self.assertIn("slider12 = choice - 4", self.help)

    def test_package_and_rejected_frame_pipeline(self):
        self.assertIn("//   bloomscope_velocity.jsfx-inc\n", self.main)
        self.assertLess(self.main.index("import bloomscope_notes.jsfx-inc"),
                        self.main.index("import bloomscope_velocity.jsfx-inc"))
        self.assertLess(self.main.index("draw_plot();"), self.main.index("draw_velocity_gates();"))
        self.assertLess(self.main.index("draw_velocity_gates();"), self.main.index("draw_notes();"))
        self.assertIn("g_velocity_active && g_panels_fit", self.module)
        self.assertIn("g_midi_visible = 0;\n  calculate_layout();", self.main)

    def test_snapshot_only_no_ingest_or_memory_allocation(self):
        for forbidden in ("midirecv(", "midisend(", "capture_sample(", "gmem[", "atomic_add(",
                          "MEM_MIDI_RECORD", "MEM_MIDI_END", "spl0", "spl1"):
            self.assertNotIn(forbidden, self.module)
        self.assertIn("mem[MEM_MIDI_VISIBLE + k] && note_field(k, 7)", self.module)
        self.assertIn("note_field(k, 5) == 1 && note_field(k, 1) <= snap_now_t", self.module)
        self.assertIn("value = note_field(k, 4)", self.module)
        self.assertIn("target = note_row_bar(note_field(k, 2), row_h)", self.module)

    def test_timing_replacement_strip_retention_and_connector_modes(self):
        self.assertIn("slider12 == 0 || note_field(k, 7) == 0", self.notes)
        self.assertIn("slider12 == 0 ? draw_note_plot_head(on", self.notes)
        self.assertIn("draw_note_arrow(x1, y, g_note_marker_h, 0)", self.notes)
        self.assertIn("draw_note_arrow(x2, y - 1, g_note_marker_h, 1)", self.notes)
        self.assertIn("slider10 == 2 ?", self.module)
        self.assertIn("draw_guide_line(x, velocity_y(value, 0), target, off)", self.module)
        self.assertIn("event_colour(off, 0.16)", self.module)
        self.assertIn("event_colour(off, 0.42)", self.module)
        self.assertIn("event_colour(0, 0.55)", self.module)

    def test_neutral_axis_keeps_endpoint_labels_without_ticks(self):
        axis = self.module.split("function draw_velocity_axis()", 1)[1]
        tick = self.module.split("function velocity_axis_tick(", 1)[1].split(
            "function draw_velocity_axis()", 1)[0]
        self.assertIn("gfx_line(g_plot_x + g_plot_w - 1, top, g_plot_x + g_plot_w - 1, bottom)", axis)
        plot = (SRC / "bloomscope_plot.jsfx-inc").read_text()
        self.assertIn("gfx_line(g_plot_x + g_plot_w - 1, y0, g_plot_x + g_plot_w - 1, y0 + g_panel_h)", plot)
        self.assertIn("gfx_r = 0.30; gfx_g = 0.31; gfx_b = 0.37; gfx_a = 1", axis)
        self.assertLess(axis.index("gfx_line("), axis.index("palette_midi(1)"))
        self.assertLess(axis.index("palette_midi(1)"), axis.index("velocity_axis_tick(127, p)"))
        self.assertIn("gfx_line(g_plot_x + g_plot_w - 1, y, g_plot_x + g_plot_w + 3, y)", tick)
        self.assertIn("value > 0 && value < 127 ? gfx_line(", tick)
        self.assertIn("palette_midi(1)", axis)
        self.assertIn("gfx_drawstr(#velocity_tick)", tick)
        self.assertIn("velocity_axis_tick(127, p)", axis)
        self.assertIn("velocity_axis_tick(0, p)", axis)

    def test_axis_labels_and_explanations(self):
        self.assertIn("velocity_axis_tick(127, p)", self.module)
        self.assertIn("velocity_axis_tick(0, p)", self.module)
        self.assertIn("g_panel_h >= 3 * AXIS_LABEL_SPACING", self.module)
        self.assertIn("g_panel_h >= 5 * AXIS_LABEL_SPACING", self.module)
        self.assertIn("Equal screen heights do not imply equivalent values", self.help)
        self.assertIn("not sustain-pedal sound or audio release", self.help)


if __name__ == "__main__":
    unittest.main(verbosity=2)
