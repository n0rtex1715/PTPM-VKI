import unittest
from pathlib import Path
from unittest.mock import patch, Mock

from src.parser import ForumParser
from src.database import DatabaseRepository


class TestForumParser(unittest.TestCase):

    def setUp(self):
        self.parser = ForumParser()

        fixture_path = (
            Path(__file__).parent /
            "fixtures" /
            "forum_page.html"
        )

        self.html = fixture_path.read_text(encoding="utf-8")

    def tearDown(self):
        self.parser.close()

    def test_parse_html_success(self):
        result = self.parser.parse_html(self.html)

        self.assertEqual(len(result), 3)

        self.assertEqual(result[0]["id"], 101)
        self.assertEqual(result[0]["name"], "Peter")

        self.assertIn(
            "<p>Первое тестовое сообщение.</p>",
            result[0]["message"]
        )

        self.assertEqual(result[1]["id"], 202)
        self.assertEqual(result[1]["name"], "Alex")

        self.assertEqual(result[2]["id"], 303)
        self.assertEqual(result[2]["name"], "Ivan")

    def test_parse_html_empty_page(self):
        result = self.parser.parse_html(
            "<html><body></body></html>"
        )

        self.assertEqual(result, [])

    @patch("src.parser.requests.Session.get")
    def test_parse_page_http_success(self, mock_get):
        mock_response = Mock()
        mock_response.text = self.html
        mock_response.raise_for_status.return_value = None

        mock_get.return_value = mock_response

        result = self.parser.parse_page(
            "https://example.com/forum"
        )

        self.assertEqual(len(result), 3)

        mock_get.assert_called_once()

    @patch("src.parser.requests.Session.get")
    def test_parse_page_http_error(self, mock_get):
        mock_get.side_effect = Exception("Network error")

        with self.assertRaises(Exception):
            self.parser.parse_page(
                "https://example.com/forum"
            )

    def test_save_to_db(self):
        repository = DatabaseRepository(":memory:")

        try:
            parsed_data = self.parser.parse_html(self.html)

            saved_count = self.parser.save_to_db(
                parsed_data,
                repository
            )

            self.assertEqual(saved_count, 3)
            self.assertIsNotNone(repository.get_by_id(101))

        finally:
            repository.close()


if __name__ == "__main__":
    unittest.main()