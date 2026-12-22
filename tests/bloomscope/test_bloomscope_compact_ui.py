"""0.1.12 regression contracts; native probes separately execute the real painter."""
from pathlib import Path
import math
import re
import unittest

SRC=Path(__file__).resolve().parents[2]/'jsfx'/'bloomscope'


def dash_rows(top,bottom,anchor=38):
    start=anchor+math.floor((math.ceil(top)-anchor)/6)*6
    out=set()
    while start<=math.floor(bottom):
        out.update(range(max(math.ceil(top),start),min(start+3,math.floor(bottom))+1))
        start+=6
    return out


class CompactUiTests(unittest.TestCase):
    def test_fragmented_guides_keep_one_dash_phase(self):
        for start in (38,38.25,44,55):
            for cut in (61,61.25,77,98):
                self.assertEqual(dash_rows(start,99),dash_rows(start,cut)|dash_rows(cut,99))
        source=(SRC/'bloomscope_notes.jsfx-inc').read_text()
        self.assertIn('g_plot_y+floor((top-g_plot_y)/6)*6',source)
        self.assertIn('x = floor(x + 0.5)',source)

    def test_bar_edges_share_the_guide_raster_without_moving_time(self):
        source=(SRC/'bloomscope_timing.jsfx-inc').read_text()
        self.assertIn('floor(a+0.5)',source)
        self.assertIn('floor(b+0.5)',source)
        self.assertNotIn('TIMING_BAR_HEIGHT+2',source)
        for x in (0,1.49,1.5,458.75,1012.8):
            self.assertLessEqual(abs(math.floor(x+.5)-x),.5)

    def test_private_gui_memory_is_bounded_and_precedes_capture(self):
        main=(SRC/'bloomscope.jsfx').read_text()
        timing=(SRC/'bloomscope_timing.jsfx-inc').read_text()
        velocity=(SRC/'bloomscope_velocity.jsfx-inc').read_text()
        self.assertIn('landmark_init(MEM_CAL_END)',main)
        self.assertIn('MEM_CAPTURE_BASE = MEM_GUI_END',main)
        self.assertIn('MEM_GUI_PACK=MEM_GUI_BADGES+CAL_CAPACITY*8*16',timing)
        self.assertIn('MEM_GUI_CALLOUT_GRID=MEM_GUI_VELOCITY+MIDI_CAPACITY*2*12',timing)
        self.assertIn('MEM_GUI_END=MEM_GUI_CALLOUT_GRID+CALL_TILE_COLS*CALL_TILE_ROWS',timing)
        self.assertIn('j=max(0,g_badge_count-64)',timing)
        self.assertIn('g_velocity_layout_budget=VELOCITY_LAYOUT_TRIES',velocity)
        self.assertIn('g_velocity_label_count<VELOCITY_CALLOUT_LIMIT',velocity)
        self.assertNotIn('gmem[',timing)
        self.assertEqual(len(re.findall(r'^slider\d+:',main,re.M)),23)
        self.assertNotIn('preview_',main+timing+velocity)

    def test_badges_keep_anchor_and_corner_geometry_and_hit_regions(self):
        source=(SRC/'bloomscope_timing.jsfx-inc').read_text()
        for token in ('g_badge_corner_x','g_badge_corner_y','timing_badge_dot(',
                      'timing_badge_hover_distance(k,kind,panel)',
                      'old_font=gfx_getfont()+1','while(attempt<24&&!found)',
                      'timing_badge_leader_intersects'):
            self.assertIn(token,source)
        self.assertNotIn('cal_put(',source)
        for path in SRC.glob('*.jsfx*'):
            self.assertNotIn('preview_',path.read_text())

    def test_labels_share_the_same_font(self):
        notes=(SRC/'bloomscope_notes.jsfx-inc').read_text()
        velocity=(SRC/'bloomscope_velocity.jsfx-inc').read_text()
        timing=(SRC/'bloomscope_timing.jsfx-inc').read_text()
        for source in (notes,velocity,timing):
            self.assertIn('gfx_setfont(5,"Arial",TIMING_LABEL_FONT,0)',source)
        self.assertIn('w+8<=g_plot_w',velocity)
        self.assertIn('w=ceil(w)+10;h=ceil(h)+6',velocity)


if __name__=='__main__':
    unittest.main()
