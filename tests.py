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


class TestAlgo(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        TxtSeeder().seed(101)

    def test__percentile_finder(self):
        pf = PercentileFinder()
        self.assertEqual(pf.method1(1), 1)
        self.assertEqual(pf.method1(10), 10)
        self.assertEqual(pf.method1(25), 25)
        self.assertEqual(pf.method1(50), 50)
        self.assertEqual(pf.method1(75), 75)
        self.assertEqual(pf.method1(90), 90)
        self.assertEqual(pf.method1(99), 99)


if __name__ == "__main__":
    unittest.main()