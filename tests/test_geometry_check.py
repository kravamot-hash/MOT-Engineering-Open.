import unittest
from geometry_check import compare


def model(*members, unit="mm"):
    return {"unit": unit, "members": list(members)}


def member(key="B1", start=None, end=None):
    return {"id": key, "start": start if start is not None else [0, 0, 0],
            "end": end if end is not None else [1000, 0, 0]}


class GeometryTests(unittest.TestCase):
    def test_equal(self):
        self.assertTrue(compare(model(member()), model(member()))["ok"])

    def test_reversed_endpoints(self):
        self.assertTrue(compare(model(member()), model(member(
            start=[1000, 0, 0], end=[0, 0, 0])))["ok"])

    def test_missing_and_unexpected(self):
        r = compare(model(member("B1")), model(member("B2")))
        self.assertEqual(r["missing"], ["B1"])
        self.assertEqual(r["unexpected"], ["B2"])
        self.assertFalse(r["ok"])

    def test_shift(self):
        r = compare(model(member()), model(member(start=[0, 10, 0], end=[1000, 10, 0])))
        self.assertEqual(r["changed"][0]["endpoint_error_mm"], 10)
        self.assertEqual(r["changed"][0]["length_error_mm"], 0)

    def test_length(self):
        r = compare(model(member()), model(member(end=[1010, 0, 0])))
        self.assertEqual(r["changed"][0]["length_error_mm"], 10)

    def test_tolerance_inclusive(self):
        self.assertTrue(compare(model(member()), model(member(end=[1001, 0, 0])), 1)["ok"])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            compare(model(member(), member()), model())

    def test_zero_length(self):
        with self.assertRaises(ValueError):
            compare(model(member(end=[0, 0, 0])), model())

    def test_nonfinite(self):
        with self.assertRaises(ValueError):
            compare(model(member(end=[float("nan"), 0, 0])), model())

    def test_boolean_coordinate(self):
        with self.assertRaises(ValueError):
            compare(model(member(end=[True, 0, 0])), model())

    def test_units(self):
        with self.assertRaises(ValueError):
            compare(model(member(), unit="m"), model())

    def test_negative_tolerance(self):
        with self.assertRaises(ValueError):
            compare(model(), model(), -1)

    def test_empty(self):
        self.assertTrue(compare(model(), model())["ok"])


if __name__ == "__main__":
    unittest.main()
