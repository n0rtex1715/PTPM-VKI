import re
import requests

from bs4 import BeautifulSoup


class ForumParser:
    """Парсер сообщений с форумов и HTML-страниц."""

    HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8"
    }

    def __init__(self, timeout: int = 10):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)

    @staticmethod
    def _extract_id(element):
        """Извлечение ID сообщения из HTML-элемента."""

        for attribute in ("data-comment-id", "data-post-id", "data-id"):
            value = element.get(attribute)

            if value and str(value).isdigit():
                return int(value)

        element_id = element.get("id", "")

        match = re.search(
            r"(?:comment|post|message)[-_]?(\d+)",
            element_id,
            re.IGNORECASE
        )

        if match:
            return int(match.group(1))

        link = element.find(
            "a",
            href=re.compile(r"(?:comment|post|message)[-_=/]?(\d+)", re.I)
        )

        if link:
            match = re.search(
                r"(?:comment|post|message)[-_=/]?(\d+)",
                link.get("href", ""),
                re.IGNORECASE
            )

            if match:
                return int(match.group(1))

        return None

    @staticmethod
    def _extract_author(element):
        """Извлечение имени автора сообщения."""

        selectors = [
            ".author",
            ".username",
            ".user-name",
            ".comment-author",
            ".post-author",
            "[data-author]"
        ]

        for selector in selectors:
            author = element.select_one(selector)

            if author:
                if author.has_attr("data-author"):
                    return author["data-author"].strip()

                return author.get_text(strip=True)

        return None

    @staticmethod
    def _extract_message(element):
        """Извлечение HTML-содержимого сообщения."""

        selectors = [
            ".comment-content",
            ".post-content",
            ".message-content",
            ".comment-body",
            ".post-body",
            ".message-body",
            ".content"
        ]

        for selector in selectors:
            message = element.select_one(selector)

            if message:
                return message.decode_contents().strip()

        return None

    def parse_html(self, html: str) -> list:
        """Разбор HTML и извлечение сообщений."""

        soup = BeautifulSoup(html, "lxml")

        selectors = [
            "[data-comment-id]",
            "[data-post-id]",
            ".comment[id]",
            ".post[id]",
            ".message[id]"
        ]

        elements = soup.select(",".join(selectors))

        # Убираем повторения элементов, найденных разными селекторами.
        unique_elements = list(dict.fromkeys(elements))

        parsed_data = []
        used_ids = set()

        for element in unique_elements:
            comment_id = self._extract_id(element)
            username = self._extract_author(element)
            message = self._extract_message(element)

            if comment_id is None or not username or not message:
                continue

            if comment_id in used_ids:
                continue

            used_ids.add(comment_id)

            parsed_data.append({
                "id": comment_id,
                "name": username,
                "message": message
            })

        return parsed_data

    def parse_page(self, url: str) -> list:
        """Загрузка страницы и извлечение сообщений."""

        if not isinstance(url, str):
            raise TypeError("URL должен быть строкой.")

        if not url.startswith(("http://", "https://")):
            raise ValueError("Некорректный URL.")

        response = self.session.get(
            url,
            timeout=self.timeout
        )

        response.raise_for_status()

        return self.parse_html(response.text)

    @staticmethod
    def save_to_db(parsed_data: list, repository) -> int:
        """Сохранение полученных сообщений в базу данных."""

        saved_count = 0

        for comment in parsed_data:
            repository.add(
                comment_id=comment["id"],
                username=comment["name"],
                message=comment["message"]
            )

            saved_count += 1

        return saved_count

    def close(self):
        self.session.close()