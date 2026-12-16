def add_assignment(assignments, subject, title, deadline):
    assignments.append(
        {
            "subject": subject,
            "title": title,
            "deadline": deadline,
            "done": False,
        }
    )


def list_assignments(assignments):
    if not assignments:
        return "Список заданий пуст."
    output = ""
    for i, a in enumerate(assignments):
        mark = "X" if a["done"] else " "
        output += (
            f"{i}. [{mark}] {a['subject']}: {a['title']} (срок: {a['deadline']})\n"
        )
    return output


def mark_done(assignments, index):
    if index < 0 or index >= len(assignments):
        return f"Задание с индексом {index} не найдено."
    assignments[index]["done"] = True
    return f"Задание '{assignments[index]['title']}' отмечено как выполненное."
