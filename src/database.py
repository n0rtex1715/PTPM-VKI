import sqlite3
from typing import Optional


class DatabaseRepository:
    """Репозиторий для хранения комментариев в SQLite."""

    MAX_NAME_LENGTH = 256
    MAX_MESSAGE_LENGTH = 8096

    def __init__(self, database_path: str):
        if not isinstance(database_path, str):
            raise TypeError("Путь к базе данных должен быть строкой.")

        self.database_path = database_path
        self.connection = sqlite3.connect(database_path)
        self.connection.row_factory = sqlite3.Row

        self._create_table()

    def _create_table(self):
        """Создание таблицы комментариев."""

        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL CHECK(length(name) <= 256),
                message TEXT NOT NULL CHECK(length(message) <= 8096)
            )
        """)

        self.connection.commit()

    @staticmethod
    def _validate_id(comment_id: int):
        if isinstance(comment_id, bool) or not isinstance(comment_id, int):
            raise TypeError("ID комментария должен быть целым числом.")

    @classmethod
    def _validate_name(cls, username: str):
        if not isinstance(username, str):
            raise TypeError("Имя пользователя должно быть строкой.")

        if not username:
            raise ValueError("Имя пользователя не может быть пустым.")

        if len(username) > cls.MAX_NAME_LENGTH:
            raise ValueError("Имя пользователя не должно превышать 256 символов.")

    @classmethod
    def _validate_message(cls, message: str):
        if not isinstance(message, str):
            raise TypeError("Сообщение должно быть строкой.")

        if not message:
            raise ValueError("Сообщение не может быть пустым.")

        if len(message) > cls.MAX_MESSAGE_LENGTH:
            raise ValueError("Сообщение не должно превышать 8096 символов.")

    @staticmethod
    def _row_to_dict(row):
        return dict(row) if row else None

    def get_by_id(self, comment_id: int) -> Optional[dict]:
        """Получение комментария по ID."""

        self._validate_id(comment_id)

        cursor = self.connection.execute(
            "SELECT id, name, message FROM comments WHERE id = ?",
            (comment_id,)
        )

        return self._row_to_dict(cursor.fetchone())

    def get_by_name(self, username: str) -> list:
        """Получение всех комментариев пользователя."""

        self._validate_name(username)

        cursor = self.connection.execute(
            "SELECT id, name, message FROM comments WHERE name = ? ORDER BY id",
            (username,)
        )

        return [dict(row) for row in cursor.fetchall()]

    def add(self, comment_id: int, username: str, message: str) -> bool:
        """Добавление нового комментария."""

        self._validate_id(comment_id)
        self._validate_name(username)
        self._validate_message(message)

        self.connection.execute(
            "INSERT INTO comments (id, name, message) VALUES (?, ?, ?)",
            (comment_id, username, message)
        )

        self.connection.commit()
        return True

    def update(self, comment_id: int, new_message: str) -> bool:
        """Изменение текста существующего комментария."""

        self._validate_id(comment_id)
        self._validate_message(new_message)

        cursor = self.connection.execute(
            "UPDATE comments SET message = ? WHERE id = ?",
            (new_message, comment_id)
        )

        self.connection.commit()

        return cursor.rowcount > 0

    def delete(self, comment_id: int) -> bool:
        """Удаление комментария по ID."""

        self._validate_id(comment_id)

        cursor = self.connection.execute(
            "DELETE FROM comments WHERE id = ?",
            (comment_id,)
        )

        self.connection.commit()

        return cursor.rowcount > 0

    def close(self):
        """Закрытие соединения с базой данных."""

        if self.connection:
            self.connection.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()