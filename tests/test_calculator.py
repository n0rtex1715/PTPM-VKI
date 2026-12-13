"""End-to-end tests for the GlobalSQA Simple Calculator."""

import os
import unittest

from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from pages.calculator_page import CalculatorPage


class TestCalculator(unittest.TestCase):
    def setUp(self):
        options = Options()
        if os.getenv("HEADLESS", "1").lower() not in {"0", "false", "no"}:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1280,900")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        self.driver = webdriver.Chrome(options=options)
        self.page = CalculatorPage(self.driver).open()

    def tearDown(self):
        if hasattr(self, "driver"):
            self.driver.quit()

    def calculate(self, first: int, operation: str, second: int) -> str:
        self.page.set_first_number(first)
        self.page.set_second_number(second)
        self.page.select_operation(operation)
        return self.page.get_result()

    def test_addition(self):
        self.assertEqual(self.calculate(7, "+", 5), "12")

    def test_subtraction_and_negative_result(self):
        self.assertEqual(self.calculate(3, "-", 8), "-5")

    def test_multiplication(self):
        self.assertEqual(self.calculate(-4, "*", 6), "-24")

    def test_division(self):
        self.assertEqual(self.calculate(20, "/", 4), "5")

    def test_exponentiation_when_supported(self):
        # The published demo currently exposes only +, -, * and / on some
        # deployments; exercise ** when the application provides it.
        if "**" not in self.page.available_operations():
            self.skipTest("The live calculator does not expose the ** operation")
        self.assertEqual(self.calculate(3, "**", 4), "81")

    def test_zero_boundary(self):
        self.assertEqual(self.calculate(0, "+", 0), "0")

    def test_division_by_zero(self):
        result = self.calculate(5, "/", 0)
        self.assertEqual(result, "null")


if __name__ == "__main__":
    unittest.main()
