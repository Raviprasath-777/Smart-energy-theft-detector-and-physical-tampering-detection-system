import unittest
import json

DIVIDER_RATIO = 1.5
SENSITIVITY = 0.185
THEFT_THRESHOLD = 0.015


def compute_currents(v_src, v_con, v_src_zero=2.50, v_con_zero=2.50):
    i_in = abs(v_src - v_src_zero) / SENSITIVITY
    i_out = abs(v_con - v_con_zero) / SENSITIVITY
    i_diff = abs(i_in - i_out)
    theft = i_diff > THEFT_THRESHOLD
    return round(i_in, 3), round(i_out, 3), round(i_diff, 3), theft


def nmea_to_decimal(raw, direction):
    dot_idx = raw.find(".")
    if dot_idx < 3:
        return 0.0
    deg = float(raw[: dot_idx - 2])
    minutes = float(raw[dot_idx - 2 :])
    dec = deg + (minutes / 60.0)
    return -dec if direction in ("S", "W") else dec


class TestGridGuardSystem(unittest.TestCase):
    def test_normal_balanced_load(self):
        i_in, i_out, i_diff, theft = compute_currents(2.574, 2.574)
        self.assertEqual(i_diff, 0.0)
        self.assertFalse(theft)

    def test_bypass_theft_detection(self):
        # 0.40A input vs 0.15A authorized output -> 0.25A stolen
        v_src = 2.50 + (0.40 * SENSITIVITY)
        v_con = 2.50 + (0.15 * SENSITIVITY)
        i_in, i_out, i_diff, theft = compute_currents(v_src, v_con)
        self.assertAlmostEqual(i_diff, 0.25, places=3)
        self.assertTrue(theft)

    def test_voltage_divider_clamping(self):
        max_sensor_v = 5.0
        adc_pin_v = max_sensor_v / DIVIDER_RATIO
        self.assertLessEqual(adc_pin_v, 3.34)

    def test_gps_nmea_conversion(self):
        lat = nmea_to_decimal("1250.4360", "N")
        lng = nmea_to_decimal("08009.2040", "E")
        self.assertAlmostEqual(lat, 12.8406, places=4)
        self.assertAlmostEqual(lng, 80.1534, places=4)

    def test_dashboard_json_contract(self):
        payload = json.dumps({
            "current_in": 0.42,
            "current_out": 0.15,
            "current_diff": 0.27,
            "theft_detected": True,
            "current_theft": 0.27,
            "tamper_detected": False,
            "lat": 12.8406,
            "lng": 80.1534,
            "gps_fixed": True,
        })
        parsed = json.loads(payload)
        for key in ("current_in", "current_out", "current_diff", "theft_detected", "tamper_detected", "lat", "lng"):
            self.assertIn(key, parsed)


if __name__ == "__main__":
    unittest.main()
