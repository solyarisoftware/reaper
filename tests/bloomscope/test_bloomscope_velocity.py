"""Velocity gate geometry model and actual-source contracts, not a JSFX host test."""
from pathlib import Path
import unittest

SRC = Path(__file__).resolve().parents[2] / "jsfx" / "bloomscope"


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


def strip_head_rows(y, top, height, off, head=8):
    """Mirror panel-edge insets while keeping the velocity plateau unchanged."""
    import math
    top, bottom = math.ceil(top), math.floor(top + height)
    if off:
        base = max(top - 1, min(math.floor(y) - 1, bottom - head))
        return [base + 1 + i for i in range(head)]
    base = max(top + head - 1, min(math.floor(y), bottom))
    return [base - i for i in range(head)]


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
        self.assertIn("slider12:0<0,2,1{Timing,Velocity gate,Velocity strip}>-MIDI display", self.main)
        self.assertIn("g_velocity_active = slider12 > 0 && slider10 > 0 && g_midi_visible > 0", self.layout)
        self.assertIn("g_velocity_active ? VELOCITY_RIGHT : PLOT_RIGHT", self.layout)
        self.assertIn(">MIDI display|%sTiming (default)|%sVelocity gate", self.help)
        self.assertIn("choice >= 14 && choice <= 16", self.help)
        self.assertIn("choice >= 20 && choice <= 22", self.help)
        self.assertIn("slider12 = choice - 14", self.help)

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
        self.assertIn("target = g_midi_h > 0 ? note_row_bar(note_field(k, 2), row_h) : 0", self.module)

    def test_timing_replacement_strip_retention_and_connector_modes(self):
        self.assertIn("slider12 == 0 || note_field(k, 7) == 0", self.notes)
        self.assertIn("slider12 == 0 ? draw_note_plot_head(on", self.notes)
        self.assertIn("draw_note_arrow(x1, y, g_note_marker_h, 0)", self.notes)
        self.assertIn("draw_note_arrow(x2, y - 1, g_note_marker_h, 1)", self.notes)
        self.assertIn("slider10 == 2 && g_midi_h > 0 ?", self.module)
        self.assertIn("draw_guide_line(x,floor(velocity_y(value,0)+0.5),target,off)", self.module)
        self.assertIn("event_colour(off, 0.16)", self.module)
        self.assertIn("event_colour(off, 0.42)", self.module)
        self.assertIn("event_colour(0, slider12 == 2 ? 0.95 : 0.55)", self.module)

    def test_preview_is_opt_in_and_menu_groups_preserve_parameter_values(self):
        self.assertIn("<%sVelocity strip (preview)", self.help)
        self.assertIn("slider12 = choice - 14; sliderchange(slider12)", self.help)
        self.assertIn("choice == 38 ? palette_load()", self.help)
        self.assertIn("choice == 25 || choice == 26", self.help)
        self.assertNotIn("slider12 == 2 ? (", self.module)
        self.assertIn("velocity_strip_note(k, p)", self.module)
        preview=self.module.split("function velocity_strip_note(",1)[1].split("function velocity_gate_label(",1)[0]
        self.assertIn("head = g_note_marker_h", preview)
        self.assertIn("draw_note_arrow(x1, base, head, 0)", preview)
        self.assertIn("draw_note_arrow(x2, base, head, 1)", preview)
        for forbidden in ("note_pitch_name(","note_event_label(","gfx_drawstr(","gfx_measurestr(","MEM_MIDI_PITCH"):
            self.assertNotIn(forbidden,preview)
        self.assertNotIn("MEM_MIDI_PITCH",self.module)
        self.assertIn("draw_notes();", self.main)

    def test_pitch_strip_and_velocity_gate_share_the_note_label(self):
        formatter=self.notes.split("function note_format_label(",1)[1].split("/**",1)[0]
        self.assertIn('note_pitch_name(note_field(k,2))',formatter)
        self.assertIn('note_field(k,7) ? (',formatter)
        self.assertIn('"g%d n%d · %s v%d", note_gesture_id(k), note_id(k), #note_label, note_field(k,4)',formatter)
        self.assertIn('strcpy(#note_label, #note_event_text)',formatter)
        label=self.module.split("function velocity_gate_label(",1)[1].split("function draw_velocity_gates(",1)[0]
        self.assertIn('note_event_label(mem[b+3])',label)
        self.assertIn('gfx_measurestr(#note_label,w,h)',label)
        self.assertIn('gfx_drawstr(#note_label)',label)
        self.assertIn('!plot_callout_rect(x-2,y-2,w+4,h+4,0)',label)
        self.assertIn('gfx_line(mem[b+5],mem[b+2],mem[b+10],mem[b+11])',label)
        self.assertIn('TIMING_LABEL_FONT',label)
        self.assertIn('w+8<=g_plot_w',label)
        self.assertNotIn('w+6<=x2-x1',label)
        strip=self.notes.split("function draw_notes()",1)[1]
        self.assertIn("note_event_label(k)",strip)
        self.assertNotIn("note_pitch_name(pitch)",strip)

    def test_plot_label_modes_do_not_shorten_strip_or_tooltip_identity(self):
        self.assertIn('function note_event_label(k) ( note_format_label(k,2); );', self.notes)
        inline=self.module.split('function velocity_gate_inline_label(',1)[1].split('function velocity_callout_hover(',1)[0]
        self.assertIn('note_format_label(mem[b+3],slider23)', inline)
        self.assertNotIn('gfx_setfont(', inline)
        self.assertIn('slider23==2 ? velocity_gate_label(b) : velocity_gate_inline_label(b)', self.module)
        self.assertIn('leader ? (palette_midi(active ? 1 : 0.65);gfx_line(', self.module)
        self.assertIn('Gesture %d · Note %d · %s (MIDI %d) · velocity %d', self.help)

    def test_hidden_pitch_strip_keeps_velocity_axis_labels_and_endpoints(self):
        self.assertIn('g_midi_h = slider22 && g_midi_visible > 0 ?', self.layout)
        self.assertIn('g_velocity_active = slider12 > 0 && slider10 > 0 && g_midi_visible > 0', self.layout)
        markers = self.notes.split('function prepare_note_markers()', 1)[1].split('function note_pitch_name(', 1)[0]
        self.assertIn('g_midi_visible > 0 && g_panels_fit ? (', markers)
        self.assertIn('row_h = g_midi_rows_height / max(g_midi_pitches, 1)', markers)
        self.assertIn('min(g_note_marker_h, min(y - ceil(ly), floor(ly + row_h) - 1 - y))', markers)
        self.assertNotIn('g_midi_h', markers)
        for source in (self.notes, self.module):
            self.assertIn('slider10 == 2 && g_midi_h > 0', source)
        gates = self.module.split('function draw_velocity_gates()', 1)[1].split('function velocity_axis_tick(', 1)[0]
        self.assertIn('g_velocity_active && g_panels_fit', gates)
        self.assertIn('gfx_line(x1,y,x2,y);velocity_gate_store(k,p,x1,x2,y)', gates)
        self.assertIn('draw_velocity_callouts(frame_ok, cbm_open() == 0);', self.main)
        self.assertNotIn('slider22', gates)

    def test_plot_hover_covers_unlabelled_gates_and_cycles_stacked_notes(self):
        hover = self.module.split('function velocity_callout_hover(', 1)[1].split('function draw_velocity_callouts(', 1)[0]
        self.assertIn('dy<=4&&mouse_x>=mem[b]-3&&mouse_x<=mem[b+1]+3', hover)
        self.assertIn('box>=0 ? (chosen=box', hover)
        self.assertIn('count>1&&(mouse_cap&8)&&delta', hover)
        self.assertIn('note_gesture_id(k)==g_velocity_focus_gesture&&note_id(k)==g_velocity_focus_note', hover)
        self.assertIn('g_velocity_hover > 0 || g_note_hover > 0', self.help)
        self.assertIn('Shift + mouse wheel', self.help)
        self.assertLess(self.main.index('draw_calibration_markers(cal_frame_ok && frame_ok);'),
                        self.main.index('draw_velocity_callouts(frame_ok, cbm_open() == 0);'))

    def test_preview_heads_fit_all_velocities_in_split_and_short_panels(self):
        for top, height in ((38, 40), (38.25, 40), (38, 200), (244, 200)):
            for value in range(128):
                y = velocity_y(value, top, height)
                for off in (False, True):
                    rows = strip_head_rows(y, top, height, off)
                    self.assertEqual(len(rows), 8)
                    self.assertTrue(all(top <= row <= top + height for row in rows))
                    # Insetting the head never changes the plateau's transform.
                    self.assertEqual(y, velocity_y(value, top, height))

    def test_preview_uses_real_snapshot_heads_and_no_false_clipped_events(self):
        preview = self.module.split("function velocity_strip_note(", 1)[1].split(
            "function draw_velocity_gates(", 1)[0]
        self.assertIn("y = velocity_y(value, panel)", preview)
        self.assertIn("on >= snap_now_t - max(slider2, 1) && on <= snap_now_t", preview)
        self.assertIn("note_field(k, 5) == 1 && note_field(k, 1) <= snap_now_t", preview)
        self.assertIn("head > 0 && off ? (", preview)
        self.assertIn("draw_note_arrow(x1, base, head, 0)", preview)
        self.assertIn("draw_note_arrow(x2, base, head, 1)", preview)
        for state, has_on, on, end, expected in (
            (0, True, 2, 0, (True, False)),
            (2, True, 2, 3, (True, False)),
            (1, True, 0, 4, (False, True)),
            (1, True, 2, 7, (True, False)),
        ):
            gate = gate_geometry(on, end, state, has_on, 127, 5, 3,
                                 46, 600, [(38, 200)])[0]
            self.assertEqual(gate[3:], expected)
        self.assertEqual(gate_geometry(2, 3, 1, False, 64, 5, 3,
                                       46, 600, [(38, 200)]), [])

    def test_preview_and_strip_share_row_bounded_marker_size_in_same_frame(self):
        from test_bloomscope_midi import midi_strip_layout, note_arrow_primitives
        self.assertIn("head = g_note_marker_h", self.module)
        self.assertIn("head > 0 && off", self.module)
        self.assertIn("function prepare_note_markers()", self.notes)
        frame = self.main.split("  prepare_notes();", 1)[1]
        self.assertLess(frame.index("calculate_layout();"), frame.index("prepare_note_markers();"))
        self.assertLess(frame.index("prepare_note_markers();"), frame.index("draw_velocity_gates();"))
        for height in (200, 400, 800):
            for pitches in (1, 4, 8, 30, 128):
                for view in (0, 1, 2):
                    layout = midi_strip_layout(height, pitches, view)
                    for off in (False, True):
                        strip = note_arrow_primitives(100, 100, layout.marker_h, 46, 588, off)
                        overlay = note_arrow_primitives(100, 300, layout.marker_h, 46, 588, off)
                        self.assertEqual([(kind, x, w, h) for kind, x, y, w, h in strip],
                                         [(kind, x, w, h) for kind, x, y, w, h in overlay])
                        self.assertEqual(len(strip_head_rows(300, 250, 100, off, layout.marker_h)),
                                         layout.marker_h)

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
