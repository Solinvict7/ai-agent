import httpx
import pytest

from study_agent.books import (
    BASE_URL,
    TIMEOUT,
    BookSearchError,
    create_client,
    format_books,
    search_books,
)


def make_client(handler):
    return httpx.Client(base_url=BASE_URL, transport=httpx.MockTransport(handler))


def test_search_books_success():
    def handler(request):
        assert request.method == "GET"
        assert request.url.scheme == "https"
        assert request.url.host == "openlibrary.org"
        assert request.url.path == "/search.json"
        assert dict(request.url.params) == {
            "title": "python crash course",
            "fields": "title,author_name,first_publish_year",
            "limit": "3",
        }
        book = {
            "title": "Python Crash Course, 2nd Edition",
            "author_name": ["Eric Matthes"],
            "first_publish_year": 2019,
        }
        return httpx.Response(200, json={"docs": [book]})

    with make_client(handler) as client:
        books = search_books(client, "python crash course")

    assert books == [
        {
            "title": "Python Crash Course, 2nd Edition",
            "authors": ["Eric Matthes"],
            "year": 2019,
        }
    ]


@pytest.mark.parametrize(
    ("error", "message"),
    [
        (httpx.ReadTimeout, "не ответил вовремя"),
        (httpx.ConnectError, "не удалось выполнить запрос"),
    ],
)
def test_network_errors(error, message):
    def handler(request):
        raise error("сбой", request=request)

    with make_client(handler) as client:
        with pytest.raises(BookSearchError, match=message):
            search_books(client, "python")


@pytest.mark.parametrize("status", [404, 500])
def test_bad_status(status):
    def handler(request):
        return httpx.Response(status, text="error")

    with make_client(handler) as client:
        with pytest.raises(BookSearchError, match=str(status)):
            search_books(client, "python")


def test_response_is_not_json():
    def handler(request):
        return httpx.Response(200, text="<html></html>")

    with make_client(handler) as client:
        with pytest.raises(BookSearchError, match="не JSON"):
            search_books(client, "python")


@pytest.mark.parametrize(
    "data",
    [
        [],
        {},
        {"docs": None},
        {"docs": [1]},
        {"docs": [{}]},
        {"docs": [{"title": ""}]},
        {"docs": [{"title": "A", "author_name": "B"}]},
        {"docs": [{"title": "A", "first_publish_year": "2020"}]},
    ],
)
def test_incorrect_data(data):
    def handler(request):
        return httpx.Response(200, json=data)

    with make_client(handler) as client:
        with pytest.raises(BookSearchError):
            search_books(client, "python")


def test_format_empty_result():
    assert format_books([]) == "Книги не найдены."


def test_format_books():
    books = [
        {"title": "A", "authors": ["B", "C"], "year": 2020},
        {"title": "D", "authors": [], "year": None},
    ]

    assert format_books(books) == (
        "Найденные книги:\n1. A — B, C (2020)\n2. D — автор не указан (год не указан)"
    )


def test_client_settings():
    with create_client() as client:
        assert str(client.base_url).startswith("https://openlibrary.org")
        assert client.timeout == httpx.Timeout(TIMEOUT)
