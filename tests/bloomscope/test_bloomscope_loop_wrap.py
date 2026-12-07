"""Standalone policy for the previously measured early Repeat delivery case."""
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

    def test_pre_anchor_note_is_not_paired_across_an_unverified_wrap(self):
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
        _, notes = j.frame(window=15)
        early, orphan = [n for n in notes if n.pitch == 62]
        # Without loop context, the measured onset is real but its association
        # across the jump is unverified. Keep both observations, not a full gate.
        self.assertTrue(early.has_on)
        self.assertAlmostEqual(early.on, 26 + 2 / 3)
        self.assertEqual((early.kind, early.segment), (2, j.segment_id - 1))
        self.assertAlmostEqual(early.end, 26 + 2 / 3 + 128 / 48000)
        self.assertEqual((orphan.has_on, orphan.kind, orphan.segment), (False, 1, j.segment_id))
        self.assertGreater(orphan.end, early.end)


if __name__ == "__main__":
    unittest.main(verbosity=2)
