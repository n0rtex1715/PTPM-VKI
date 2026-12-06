import sqlite3
import unittest

from src.database import DatabaseRepository


class TestDatabaseRepository(unittest.TestCase):

    def setUp(self):
        """Создание временной базы данных перед каждым тестом."""

        self.db = DatabaseRepository(":memory:")

    def tearDown(self):
        """Закрытие соединения после каждого теста."""

        self.db.close()

    # ---------------- ADD ----------------

    def test_add_success(self):
        result = self.db.add(1, "Peter", "Hello world")

        self.assertTrue(result)

        comment = self.db.get_by_id(1)

        self.assertEqual(comment["name"], "Peter")
        self.assertEqual(comment["message"], "Hello world")

    def test_add_duplicate_id(self):
        self.db.add(1, "Peter", "First message")

        with self.assertRaises(sqlite3.IntegrityError):
            self.db.add(1, "Alex", "Second message")

    # ---------------- GET BY ID ----------------

    def test_get_by_id_success(self):
        self.db.add(1, "Peter", "Test message")

        result = self.db.get_by_id(1)

        self.assertIsNotNone(result)
        self.assertEqual(result["id"], 1)

    def test_get_by_id_not_found(self):
        result = self.db.get_by_id(999)

        self.assertIsNone(result)

    # ---------------- GET BY NAME ----------------

    def test_get_by_name_success(self):
        self.db.add(1, "Peter", "Message 1")
        self.db.add(2, "Peter", "Message 2")
        self.db.add(3, "Alex", "Message 3")

        result = self.db.get_by_name("Peter")

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["name"], "Peter")

    def test_get_by_name_not_found(self):
        result = self.db.get_by_name("Unknown")

        self.assertEqual(result, [])

    # ---------------- UPDATE ----------------

    def test_update_success(self):
        self.db.add(1, "Peter", "Old message")

        result = self.db.update(1, "New message")

        self.assertTrue(result)
        self.assertEqual(
            self.db.get_by_id(1)["message"],
            "New message"
        )

    def test_update_not_found(self):
        result = self.db.update(999, "New message")

        self.assertFalse(result)

    # ---------------- DELETE ----------------

    def test_delete_success(self):
        self.db.add(1, "Peter", "Test message")

        result = self.db.delete(1)

        self.assertTrue(result)
        self.assertIsNone(self.db.get_by_id(1))

    def test_delete_not_found(self):
        result = self.db.delete(999)

        self.assertFalse(result)

    # ---------------- VALIDATION ----------------

    def test_add_invalid_username_length(self):
        with self.assertRaises(ValueError):
            self.db.add(1, "A" * 257, "Message")

    def test_add_invalid_message_length(self):
        with self.assertRaises(ValueError):
            self.db.add(1, "Peter", "A" * 8097)

    def test_add_invalid_type(self):
        with self.assertRaises(TypeError):
            self.db.add("1", "Peter", "Message")


if __name__ == "__main__":
    unittest.main()