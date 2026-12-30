import random
import unittest

from seed import TxtSeeder
from algo import PercentileFinder


class TestTxtSeeder(unittest.TestCase):

    def test__seed(self):
        # clear existing file
        with open("data.txt", "w") as f:
            f.write("")

        # seed with 100 rows
        seeder = TxtSeeder()
        seeder.seed(100)

        # read file
        with open("data.txt", "r") as f:
            content = f.read()
        self.assertEqual(len(content.splitlines()), 100)

        # all values shoudl be sequential
        for i, line in enumerate(content.splitlines()):
            value = float(line)
            self.assertEqual(value, i)

    def test__seed_with_transform(self):
        # clear existing file
        with open("data.txt", "w") as f:
            f.write("")

        # seed with 100 rows
        seeder = TxtSeeder()
        seeder.seed(1000, transform=lambda x: x / 1000)

        # read file
        with open("data.txt", "r") as f:
            content = f.read()
        self.assertEqual(len(content.splitlines()), 1000)

        # all values shoudl be 0-1
        for line in content.splitlines():
            value = float(line)
            self.assertGreaterEqual(value, 0)
            self.assertLessEqual(value, 1)

    def test__seed_is_repeatable_for_python_random(self):
        seeder = TxtSeeder(seed=123)
        seeder.seed(100, transform=lambda x: random.random())
        with open("data.txt", "r") as f:
            first_run = f.read()

        seeder.seed(100, transform=lambda x: random.random())
        with open("data.txt", "r") as f:
            second_run = f.read()

        self.assertEqual(first_run, second_run)


class TestAlgo(unittest.TestCase):

    def test__percentile_finder_sequential(self):
        TxtSeeder().seed(101)

        pf = PercentileFinder()
        self.assertEqual(pf.method1(1), 1)
        self.assertEqual(pf.method1(10), 10)
        self.assertEqual(pf.method1(25), 25)
        self.assertEqual(pf.method1(50), 50)
        self.assertEqual(pf.method1(75), 75)
        self.assertEqual(pf.method1(90), 90)
        self.assertEqual(pf.method1(99), 99)

    def test__percentile_uniform(self):
        # random between -5 and 5
        TxtSeeder().seed(1_000_000, transform=lambda x: (random.random() - 0.5)*10)

        pf = PercentileFinder()
        self.assertAlmostEqual(pf.method1(0), -5, places=4)
        self.assertAlmostEqual(pf.method1(10), -4, places=4)
        self.assertAlmostEqual(pf.method1(25), -2.5, places=4)
        self.assertAlmostEqual(pf.method1(50), 0, places=4)
        self.assertAlmostEqual(pf.method1(75), 2.5, places=4)
        self.assertAlmostEqual(pf.method1(90), 4, places=4)
        self.assertAlmostEqual(pf.method1(99), 4.9, places=4)
        self.assertAlmostEqual(pf.method1(100), 5, places=4)

    def test__percentile_normal(self):
        # Normal distribution with mean 0 and stdev = 1
        TxtSeeder(seed=42).seed(1_000_000, transform=lambda x: random.gauss(0, 1))

        pf = PercentileFinder(accuracy=0.001)
        # self.assertAlmostEqual(pf.method1(2.28), -2, places=3)
        # self.assertAlmostEqual(pf.method1(31.73), -1, places=3)

        for pc, expected in (
            (2.28, -2),
            (15.87, -1),
            (50, 0),
            (84.13, 1),
            (97.72, 2),
        ):
            result = pf.method1(pc)
            self.assertTrue(expected - 0.01 < result < expected + 0.01)


if __name__ == "__main__":
    unittest.main()