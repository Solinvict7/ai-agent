from pathlib import Path

import httpx

from study_agent.agent import add_assignment, list_assignments, mark_done
from study_agent.books import BookSearchError, format_books, search_books
from study_agent.chat import ChatSession
from study_agent.storage import (
    StorageError,
    get_storage_path,
    load_assignments,
    save_assignments,
)

HELP_TEXT = """Доступные команды:
add    - добавить задание (формат: add <предмет> <название> <срок>)
list   - показать список заданий
done   - отметить задание выполненным (формат: done <номер>)
book   - найти книгу по названию (формат: book <название>)
chat   - начать диалог с помощником на основе языковой модели
help   - показать справку
exit   - выйти из программы"""


def save_changes(path: Path, assignments: list[dict]) -> None:
    try:
        save_assignments(path, assignments)
    except StorageError as error:
        print(f"Ошибка хранилища: {error}")
        print("Изменение пока есть только в памяти и может пропасть после выхода.")


def show_books(client: httpx.Client, title: str) -> None:
    try:
        print(format_books(search_books(client, title)))
    except BookSearchError as error:
        print(f"Ошибка: {error}.")


def run_cli(client: httpx.Client, chat_session: ChatSession | None) -> None:
    path = get_storage_path()
    try:
        assignments = load_assignments(path)
    except StorageError as error:
        print(f"Ошибка хранилища: {error}")
        print("Исправьте или переместите файл и запустите программу снова.")
        raise SystemExit(1) from error

    while True:
        try:
            raw = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not raw:
            continue

        parts = raw.split(maxsplit=3)
        action = parts[0].lower()

        if action in ("list", "help", "exit") and len(parts) > 1:
            print(f"Ошибка: команда {action} не принимает аргументы.")
            continue

        if action == "add":
            if len(parts) < 4:
                print("Ошибка: формат команды add <предмет> <название> <срок>")
                continue
            subject, title, deadline = parts[1], parts[2], parts[3]
            add_assignment(assignments, subject, title, deadline)
            print(f"Задание добавлено: {subject} - {title} (срок: {deadline})")
            save_changes(path, assignments)

        elif action == "list":
            print(list_assignments(assignments))

        elif action == "done":
            if len(parts) != 2:
                print("Ошибка: формат команды done <номер>")
                continue
            try:
                index = int(parts[1])
            except ValueError:
                print(f"Ошибка: '{parts[1]}' не является числом.")
                continue
            print(mark_done(assignments, index))
            if 0 <= index < len(assignments):
                save_changes(path, assignments)

        elif action == "book":
            words = raw.split(maxsplit=1)
            if len(words) < 2:
                print("Ошибка: формат команды book <название>")
                continue
            show_books(client, words[1])

        elif action == "chat":
            if chat_session is None:
                print("Чат недоступен: не заданы LLM_API_KEY и LLM_BASE_URL.")
            else:
                chat_session.run()

        elif action == "help":
            print(HELP_TEXT)

        elif action == "exit":
            print("Goodbye!")
            break

        else:
            print("Неизвестная команда. Введите 'help' для списка команд.")
