"""The measured loop-wrap case: the first note-on of the new pass keeps its pairing.

MIDI can arrive in the block before the host publishes the wrapped play position.
The note is stamped at the instant it was measured — which is the new pass's first
sample — but it was recorded while the old segment was still current. A wrap is not
a stop: the segment ends, the note does not. It keeps its measured onset, its
pending note-off still finds it, and it belongs to the audio that plays from that
instant on. Nothing is retimed and no missing note-on is invented: a note that the
host never delivered is still not drawn.
"""
import unittest

from test_bloomscope_midi import BloomScopeJointModel, on, off


class LoopWrapTests(unittest.TestCase):
    def test_fresh_play_captures_note_at_project_zero(self):
        j = BloomScopeJointModel()
        j.block(-512 / 48000, 384, reset=False)
        j.block(-128 / 48000, 384, [on(128, pitch=62, velocity=88)], reset=False)
        j.block(256 / 48000, 384, reset=False)
        audio, notes = j.frame(window=15)
        self.assertEqual(len(notes), 1)
        self.assertTrue(notes[0].has_on)
        self.assertAlmostEqual(notes[0].on, 0)

    def test_first_wrapped_note_keeps_its_pairing_and_its_measured_onset(self):
        # Measured host observation: loop [0, 26 2/3 s), 48 kHz / 384 samples;
        # first D4 arrives at block position 26.661333... with offset 256, so its
        # instant is exactly 26.666666... — the first sample of the new pass.
        j = BloomScopeJointModel()
        j.block(26 + 1984 / 3000, 384,
                [on(256, pitch=62, velocity=88)], reset=False)
        for i in range(104):
            t = (128 + i * 384) / 48000
            events = [off(320, pitch=62)] if i == 103 else ()
            j.block(t, 384, events, reset=False)
        audio, notes = j.frame(window=15)
        d4 = [n for n in notes if n.pitch == 62]
        self.assertEqual(len(d4), 1, "the wrapped note must be one note, not a note and an orphan")
        self.assertTrue(d4[0].has_on, "an off without its on is the bug this test documents")
        self.assertAlmostEqual(d4[0].on, 26 + 2 / 3)
        self.assertEqual(d4[0].kind, 1, "the note-off arriving after the wrap must pair")
        self.assertGreater(d4[0].end, d4[0].on)
        # It belongs to the pass that started with it, not to the one that ended.
        self.assertEqual(d4[0].segment, j.segment_id)
        self.assertFalse(any(n.kind == 1 and not n.has_on for n in j.held()),
                         "no unmatched note-off may survive a wrap")


if __name__ == "__main__":
    unittest.main(verbosity=2)
