"""Поиск книг через API Open Library."""

import httpx

BASE_URL = "https://openlibrary.org"
SEARCH_PATH = "/search.json"
FIELDS = "title,author_name,first_publish_year"
LIMIT = 3
TIMEOUT = 10.0
USER_AGENT = "ai-study-assistant (https://github.com/Solinvict7/ai-agent)"


class BookSearchError(Exception):
    """Не удалось получить список книг."""


def create_client() -> httpx.Client:
    """Создать клиент для Open Library. Проверка TLS включена по умолчанию."""
    return httpx.Client(
        base_url=BASE_URL,
        timeout=TIMEOUT,
        headers={"User-Agent": USER_AGENT},
    )


def search_books(client: httpx.Client, title: str) -> list[dict]:
    """Найти книги по названию."""
    params = {"title": title, "fields": FIELDS, "limit": LIMIT}
    try:
        response = client.get(SEARCH_PATH, params=params)
        response.raise_for_status()
    except httpx.TimeoutException as error:
        raise BookSearchError("сервис не ответил вовремя") from error
    except httpx.HTTPStatusError as error:
        status = error.response.status_code
        raise BookSearchError(f"сервис вернул статус HTTP {status}") from error
    except (httpx.HTTPError, UnicodeError) as error:
        raise BookSearchError("не удалось выполнить запрос к сервису") from error

    try:
        data = response.json()
    except ValueError as error:
        raise BookSearchError("сервис вернул не JSON") from error

    return _parse_books(data)


def _parse_books(data: object) -> list[dict]:
    if not isinstance(data, dict) or not isinstance(data.get("docs"), list):
        raise BookSearchError("в ответе нет списка книг")
    return [_parse_book(item) for item in data["docs"]]


def _parse_book(item: object) -> dict:
    if not isinstance(item, dict):
        raise BookSearchError("неверная запись о книге в ответе")

    title = item.get("title")
    if not isinstance(title, str) or not title:
        raise BookSearchError("в ответе нет названия книги")

    # Автора и года у книги может не быть.
    authors = item.get("author_name", [])
    if not isinstance(authors, list) or not all(isinstance(a, str) for a in authors):
        raise BookSearchError("неверный список авторов в ответе")

    year = item.get("first_publish_year")
    if year is not None and not isinstance(year, int):
        raise BookSearchError("неверный год издания в ответе")

    return {"title": title, "authors": authors, "year": year}


def format_books(books: list[dict]) -> str:
    """Собрать текст для вывода пользователю."""
    if not books:
        return "Книги не найдены."

    lines = ["Найденные книги:"]
    for number, book in enumerate(books, start=1):
        authors = ", ".join(book["authors"]) or "автор не указан"
        year = book["year"] or "год не указан"
        lines.append(f"{number}. {book['title']} — {authors} ({year})")
    return "\n".join(lines)
