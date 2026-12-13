"""Page Object for the GlobalSQA Simple Calculator application."""

import re
from typing import Final

from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


class CalculatorPage:
    URL: Final = "https://www.globalsqa.com/angularJs-protractor/SimpleCalculator/"

    # Keep selectors in the Page Object; tests should use only its public API.
    _OPERATION_SELECT: Final = (By.CSS_SELECTOR, "select[ng-model='operation']")
    _ALL_SELECTS: Final = (By.TAG_NAME, "select")
    _INCREASE_FIRST: Final = (By.XPATH, "(//button[normalize-space(.)='+1'])[1]")
    _DECREASE_FIRST: Final = (By.XPATH, "(//button[normalize-space(.)='-1'])[1]")
    _INCREASE_SECOND: Final = (By.XPATH, "(//button[normalize-space(.)='+1'])[2]")
    _DECREASE_SECOND: Final = (By.XPATH, "(//button[normalize-space(.)='-1'])[2]")
    _BODY: Final = (By.TAG_NAME, "body")
    _RESULT_PATTERN: Final = re.compile(r"=\s*(-?\d+(?:\.\d+)?|Infinity|NaN|null)\b")

    def __init__(self, driver, timeout: int = 10):
        self._driver = driver
        self._wait = WebDriverWait(driver, timeout)

    def open(self):
        self._driver.get(self.URL)
        self._wait.until(EC.presence_of_element_located(self._BODY))
        self._wait.until(EC.presence_of_element_located(self._ALL_SELECTS))
        return self

    def _select_element(self):
        try:
            return self._driver.find_element(*self._OPERATION_SELECT)
        except NoSuchElementException:
            # The demo markup has changed its Angular attribute before; retain
            # a semantic fallback to the page's operation dropdown.
            selects = self._driver.find_elements(*self._ALL_SELECTS)
            if not selects:
                raise
            return selects[0]

    def available_operations(self) -> tuple[str, ...]:
        select = Select(self._select_element())
        return tuple(option.text.strip() for option in select.options)

    def select_operation(self, operation: str):
        select = Select(self._select_element())
        available = {option.text.strip() for option in select.options}
        if operation not in available:
            raise ValueError(
                f"Operation {operation!r} is not available; found {sorted(available)!r}"
            )
        select.select_by_visible_text(operation)

    def set_first_number(self, number: int):
        self._set_number(number, self._INCREASE_FIRST, self._DECREASE_FIRST)

    def set_second_number(self, number: int):
        self._set_number(number, self._INCREASE_SECOND, self._DECREASE_SECOND)

    def _set_number(self, number: int, increase_locator, decrease_locator):
        if not isinstance(number, int):
            raise TypeError("This calculator's +/- controls accept integer values only")
        locator = increase_locator if number >= 0 else decrease_locator
        for _ in range(abs(number)):
            self._wait.until(EC.element_to_be_clickable(locator)).click()

    def get_result(self) -> str:
        """Return the displayed calculation result as text."""
        def result_is_displayed(driver):
            text = driver.find_element(*self._BODY).text
            matches = self._RESULT_PATTERN.findall(text)
            return matches[-1] if matches else False

        return self._wait.until(result_is_displayed)
