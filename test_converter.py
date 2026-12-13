import unittest
from converter import Converter


class TestConverter(unittest.TestCase):

    # Проверка положительных значений
    def test_positive_values(self):
        self.assertEqual(Converter.do(65.7), 65)
        self.assertEqual(Converter.do(1.5), 1)
        self.assertEqual(Converter.do(99.9), 99)

    # Проверка верхней границы
    def test_upper_boundary(self):
        self.assertEqual(Converter.do(100.7), 1000)
        self.assertEqual(Converter.do(150.5), 1000)

    # Проверка отрицательных значений
    def test_negative_values(self):
        self.assertEqual(Converter.do(-10.5), -15)
        self.assertEqual(Converter.do(-1.5), -6)
        self.assertEqual(Converter.do(-30.4), -35)

    # Проверка нижней границы
    def test_lower_boundary(self):
        self.assertEqual(Converter.do(-30.5), -2000)
        self.assertEqual(Converter.do(-50.0), -2000)
        self.assertEqual(Converter.do(-100.5), -2000)

    # Проверка исключения при нуле
    def test_zero_exception(self):
        with self.assertRaises(ValueError):
            Converter.do(0.0)


    def test_1(self):
        self.assertEqual(Converter.do(-60), -2000)


if __name__ == "__main__":
    unittest.main()