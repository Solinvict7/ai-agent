from study_agent.agent import add_assignment, list_assignments, mark_done

HELP_TEXT = """Доступные команды:
add    - добавить задание (формат: add <предмет> <название> <срок>)
list   - показать список заданий
done   - отметить задание выполненным (формат: done <номер>)
help   - показать справку
exit   - выйти из программы"""


def run_cli() -> None:
    assignments: list[dict] = []

    while True:
        try:
            command = input("> ").strip().lower()
        except EOFError:
            print("\nGoodbye!")
            break

        if not command:
            continue

        parts = command.split(maxsplit=3)
        action = parts[0]

        if action == "add":
            if len(parts) < 4:
                print("Ошибка: формат команды add <предмет> <название> <срок>")
                continue
            subject, title, deadline = parts[1], parts[2], parts[3]
            add_assignment(assignments, subject, title, deadline)
            print(f"Задание добавлено: {subject} - {title} (срок: {deadline})")

        elif action == "list":
            print(list_assignments(assignments))

        elif action == "done":
            if len(parts) < 2:
                print("Ошибка: формат команды done <номер>")
                continue
            try:
                index = int(parts[1])
            except ValueError:
                print(f"Ошибка: '{parts[1]}' не является числом.")
                continue
            print(mark_done(assignments, index))

        elif action == "help":
            print(HELP_TEXT)

        elif action == "exit":
            print("Goodbye!")
            break

        else:
            print("Неизвестная команда. Введите 'help' для списка команд.")
