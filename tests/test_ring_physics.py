import sys, os, math, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
import mars_outpost as m

class RingPhysicsTests(unittest.TestCase):
    def test_ground_ring_resultant(self):
        r = m.calculate_artificial_gravity_rpm(32.5, 3.72)
        self.assertAlmostEqual(r['rpm'], 3.23, places=2)
        self.assertAlmostEqual(r['radial_accel_m_s2'], 3.72, places=3)
        self.assertAlmostEqual(r['resultant_m_s2'], 5.26, places=2)
        self.assertAlmostEqual(r['tilt_from_vertical_deg'], 45.0, delta=0.1)
    def test_stop_keeps_mars_gravity(self):
        s = m.ring_gravity_state(32.5, 0)
        self.assertEqual(s['radial_accel_m_s2'], 0)
        self.assertAlmostEqual(s['resultant_m_s2'], 3.72, places=6)
        self.assertEqual(s['tilt_from_vertical_deg'], 0)
    def test_floor_radius_differs_from_centreline(self):
        floor_r = (m.RING_R + m.RING_TUBE - m.RING_WALL) * m.MODEL_TO_METRE
        self.assertAlmostEqual(floor_r, 39.625, places=4)
        s = m.ring_gravity_state(floor_r, 3.2307)
        self.assertGreater(s['resultant_m_s2'], 5.26)
    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            m.calculate_artificial_gravity_rpm(0)
        with self.assertRaises(ValueError):
            m.ring_gravity_state(32.5, -1)

if __name__ == '__main__':
    unittest.main(verbosity=2)
