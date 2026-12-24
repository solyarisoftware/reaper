"""Offline reference and static checks. Does not execute EEL2."""
import math
import unittest
from .test_header import SOURCE


def mix(l, r, x, y):
    return ((100-l)*x+(100-r)*y)/200, ((100+l)*x+(100+r)*y)/200


class Matrix(unittest.TestCase):
    def test_source_contract(self):
        for line in ('ta = (slider1+100)*0.005;', 'tb = (slider2+100)*0.005;',
                     'spl0=left_in*(1-a)+right_in*(1-b);', 'spl1=left_in*a+right_in*b;'):
            self.assertIn(line, SOURCE)

    def test_normal_reverse_and_sum(self):
        for x,y in [(1,0),(0,1),(1,1),(1,-1),(.2,-.8)]:
            self.assertEqual(mix(-100,100,x,y),(x,y))
            self.assertEqual(mix(100,-100,x,y),(y,x))
            for channel in mix(0,0,x,y):
                self.assertAlmostEqual(channel,(x+y)/2)
        self.assertEqual(mix(-100,-100,1,1),(2,0))

    def test_snap(self):
        self.assertEqual(SOURCE.count('snapped=snap_target('), 2)
        self.assertIn('abs(raw)<=3 && (snapped || raw*previous<0)', SOURCE)
        for sign in (-1, 1):
            previous, locked = 2 * sign, False
            for value, alt, expected in [(-2,False,0), (-3,False,0), (-3.5,False,-3.5),
                                         (2,True,2), (2,False,2), (1.5,False,0), (-5,False,-5)]:
                raw = value * sign
                locked = not alt and (abs(raw) <= 1.5 or
                                      (abs(raw) <= 3 and (locked or raw * previous < 0)))
                self.assertEqual(0 if locked else raw, expected * sign)
                previous = raw

    def test_single_input_writes(self):
        self.assertIn('gesture==1 ? edit_inputs(bound(l0+delta,-100,100),0,1)', SOURCE)
        self.assertIn('gesture==2 ? edit_inputs(0,bound(r0+delta,-100,100),2)', SOURCE)
        self.assertIn('mask = inputs &', SOURCE)
        self.assertIn('mask&1 ? slider1=a;', SOURCE)
        self.assertIn('mask&2 ? slider2=b;', SOURCE)

    def test_mirror_preserves_signed_width(self):
        self.assertIn('edit_pair(-slider2,-slider1)', SOURCE)
        self.assertIn('action==1 ? mirror_position()', SOURCE)
        self.assertIn('mirror_pending=on_mid && bypass_snap', SOURCE)
        self.assertIn('max(abs(mouse_x-px),abs(mouse_y-py))<4 ? mirror_position()', SOURCE)
        for left, right in [(-80, -20), (20, -40), (-49.75, -49.75), (-100, 100)]:
            ml, mr = -right, -left
            self.assertEqual(mr - ml, right - left)
            self.assertEqual(ml + mr, -(left + right))
            self.assertEqual((-mr, -ml), (left, right))

    def test_perspective(self):
        self.assertIn('|Reverse stereo|Flip perspective||Center position\\tDouble-click tick|Collapse to mono\\tShift + double-click tick||%sStage Arc view|%sLinear view||Reset to full stereo\\tDouble-click empty area', SOURCE)
        self.assertIn('action==2 ? reverse_stereo()', SOURCE)
        self.assertIn('action==3 ? flip_perspective()', SOURCE)
        self.assertIn('edit_pair(slider2,slider1)', SOURCE.split('function reverse_stereo()')[1].split('function ')[0])
        self.assertIn('edit_pair(-slider1,-slider2)', SOURCE.split('function flip_perspective()')[1].split('@sample')[0])
        for left, right in [(-72, -28), (72, 28), (-60, 60), (-40, -40), (0, 0), (0, 12.5)]:
            flipped = -left, -right
            self.assertEqual(tuple(-p for p in flipped), (left, right))
            self.assertEqual(mix(*flipped, .25, -.75), mix(left, right, .25, -.75)[::-1])

    def test_arc_mapping_and_fallback(self):
        self.assertIn('@gfx 800 460', SOURCE)
        self.assertIn('arc_fits=ar>=112;', SOURCE)
        self.assertIn('arc_view=!linear_view && arc_fits;', SOURCE)
        self.assertIn('atan2(x-ax,max(0,ay-y))*200/$pi', SOURCE)
        self.assertIn('action==8 ? edit_pair(-100,100)', SOURCE)
        self.assertIn('!arc_drag && abs(dy)>abs(dx)', SOURCE)
        for width, height, expected in [(800,460,True), (800,220,False), (280,460,False), (560,360,True)]:
            radius = min(width//2-68, height-34-90)
            self.assertEqual(radius >= 112, expected)
            if not expected:
                continue
            for pan in range(-100,101):
                angle = math.pi*pan/200
                for offset in (-18, 0, 18):
                    x = (radius+offset)*math.sin(angle)
                    y = -(radius+offset)*math.cos(angle)
                    self.assertAlmostEqual(math.atan2(x, max(0,-y))*200/math.pi, pan)
                    self.assertAlmostEqual(math.hypot(x,y), radius+offset)

    def test_handle_labels_share_anchor(self):
        gui = SOURCE.split('@gfx')[-1]
        self.assertIn('draw_handle(xl,yl,"L",-1); draw_handle(xr,yr,"R",0);', gui)
        self.assertIn('x=floor(x+0.5); y=floor(y+0.5);', SOURCE)
        self.assertIn('gfx_x=x-floor((tw-1)/2)+x_adjust; gfx_y=y-floor((th-1)/2);', SOURCE)
        for left in (-80.4, -80.0, 36.6, 0.5, -0.5):
            anchor = math.floor(left+0.5)
            self.assertLessEqual(abs(anchor-left), 0.5)
            self.assertEqual(math.floor(anchor+0.5), anchor)

    def test_native_antialiased_arcs(self):
        band = SOURCE.split('function arc_band')[1].split('function mask_wedge')[0]
        self.assertIn('gfx_arc(ax,ay,ar-h+0.5+j*0.5,a,b,1);', band)
        self.assertIn('loop(4*h-1,', band)
        self.assertNotIn('gfx_triangle', band)

    def test_compact_stacking(self):
        self.assertLess(SOURCE.index('radius=bound(floor(gfx_h/2)-1'),
                        SOURCE.index('stacked=abs(xl-xr)<=2*(radius+10)'))
        radius = min(12, 30 // 2 - 1)
        self.assertLess((800 - 38) * .03, 2 * (radius + 10))

    def test_sample_ramp_contract(self):
        sample = SOURCE.split('@sample')[1].split('@gfx')[0]
        for statement in ('a=goal_a=ta; b=goal_b=tb;', 'ta!=goal_a || tb!=goal_b',
                          'remaining=max(1,floor(srate*0.005+0.5));',
                          'da=(ta-a)/remaining; db=(tb-b)/remaining;',
                          'a+=da; b+=db; remaining-=1;', 'remaining==0 ? (a=goal_a; b=goal_b;)'):
            self.assertIn(statement, sample)

    def test_signed_drag(self):
        self.assertIn('raw_span=(r0-l0)/2-dy;', SOURCE)
        self.assertIn('half=snapped ? 0 : bound(raw_span,-limit_span,limit_span);', SOURCE)
        def drag(l, r, dy):
            c = (l+r)/2
            limit = 100-abs(c)
            h = max(-limit, min(limit, (r-l)/2-dy))
            return c-h, c+h
        self.assertEqual(drag(-35,35,35), (0,0))
        self.assertEqual(drag(-35,35,70), (35,-35))
        self.assertEqual(drag(35,-35,-70), (-35,35))
        self.assertEqual(drag(-77,-25,52), (-25,-77))
        self.assertEqual(drag(-77,-25,200), (-2,-100))

    def test_mono_in_place(self):
        gui = SOURCE.split('@gfx')[-1]
        self.assertIn('last_link==force_link', gui)
        self.assertIn('on_mid && force_link', gui)
        self.assertIn('midpoint=(l0+r0)/2; edit_pair(midpoint,midpoint);', gui)
        for left, right in [(-80,-20), (80,20), (-100,100), (40,40), (-80,-19.5)]:
            c = (left+right)/2
            self.assertEqual(mix(c,c,1,-1), (0,0))
            self.assertEqual(mix(c,c,1,1), mix(left,right,1,1))

    def test_original_side_gain(self):
        gui = SOURCE.split('@gfx')[-1]
        self.assertIn('width_pct=abs(slider2-slider1)/2;', gui)
        self.assertIn('width_pct>0 ? sprintf', gui)
        self.assertIn('20*log10(width_pct/100)', gui)
        for left, right, expected in [(-100,100,0), (-80,-20,-10.5), (-20,-80,-10.5)]:
            x, y = mix(left,right,1,-1)
            self.assertEqual(round(20*math.log10(abs(x-y)/2),1), expected)

    def test_mono_sum(self):
        for l in range(-100,101):
            for r in range(-100,101):
                self.assertAlmostEqual(sum(mix(l,r,.7,-.3)),.4)

    def test_ramp_retarget(self):
        for rate in (44100,48000,96000):
            n=int(rate*.005+.5)
            value=0
            for target,count in [(1,n//2),(.1,n)]:
                step=(target-value)/n
                for _ in range(count):
                    value+=step
                    self.assertTrue(0 <= value <= 1)
            self.assertAlmostEqual(value,.1)


if __name__ == '__main__':
    unittest.main()
