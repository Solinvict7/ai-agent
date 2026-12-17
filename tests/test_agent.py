import pytest

from study_agent.agent import add_assignment, list_assignments, mark_done


@pytest.fixture
def assignments():
    items = []
    add_assignment(items, "Физика", "Лабораторная3", "Понедельник")
    add_assignment(items, "Математика", "Контрольная", "Среда")
    return items


def test_add_assignment(assignments):
    assert len(assignments) == 2
    assert assignments[1] == {
        "subject": "Математика",
        "title": "Контрольная",
        "deadline": "Среда",
        "done": False,
    }


def test_list_empty():
    assert list_assignments([]) == "Список заданий пуст."


def test_list_shows_status(assignments):
    mark_done(assignments, 1)

    result = list_assignments(assignments)

    assert "0. [ ] Физика: Лабораторная3 (срок: Понедельник)" in result
    assert "1. [X] Математика: Контрольная (срок: Среда)" in result


def test_mark_done_changes_only_selected(assignments):
    mark_done(assignments, 1)

    assert assignments[1]["done"] is True
    assert assignments[0]["done"] is False


@pytest.mark.parametrize("index", [-1, 2])
def test_mark_done_invalid_index(assignments, index):
    result = mark_done(assignments, index)

    assert "не найдено" in result
    assert [item["done"] for item in assignments] == [False, False]
