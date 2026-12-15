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
        self.assertEqual(SOURCE.count('snapped ? 3 : 1.5'), 2)
        locked = False
        for raw, alt, expected in [(2,False,2),(.5,False,0),(-3,False,0),
                                   (-3.5,False,-3.5),(-1,True,-1),(1.5,False,0)]:
            locked = not alt and abs(raw) <= (3 if locked else 1.5)
            self.assertEqual(0 if locked else raw, expected)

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
