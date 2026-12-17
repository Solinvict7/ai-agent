from pathlib import Path

import pytest

from study_agent.agent import add_assignment, mark_done
from study_agent.storage import (
    DEFAULT_PATH,
    PATH_VARIABLE,
    StorageError,
    get_storage_path,
    load_assignments,
    save_assignments,
)


@pytest.fixture
def path(tmp_path):
    return tmp_path / "data" / "assignments.json"


def test_first_run_is_empty(path):
    assert load_assignments(path) == []
    assert not path.exists()


def test_state_survives_reload(path):
    assignments = []
    add_assignment(assignments, "Физика", "Лабораторная3", "Понедельник")
    add_assignment(assignments, "Математика", "Контрольная", "Среда")
    save_assignments(path, assignments)

    loaded = load_assignments(path)
    mark_done(loaded, 1)
    save_assignments(path, loaded)
    reloaded = load_assignments(path)

    assert reloaded[0] == assignments[0]
    assert reloaded[1] == {**assignments[1], "done": True}


@pytest.mark.parametrize(
    "content",
    [
        b"",
        b"{broken",
        b"\xff\xfe",
        b"{}",
        b"[1]",
        b'[{"subject": "a"}]',
        b'[{"subject": "a", "title": "b", "deadline": "c", "done": "no"}]',
    ],
)
def test_damaged_file_raises_and_is_kept(path, content):
    path.parent.mkdir()
    path.write_bytes(content)

    with pytest.raises(StorageError):
        load_assignments(path)

    assert path.read_bytes() == content


def test_unreadable_path_raises(tmp_path):
    # Вместо файла по этому пути лежит каталог.
    with pytest.raises(StorageError):
        load_assignments(tmp_path)


def test_failed_save_keeps_old_data(path, monkeypatch):
    old = [{"subject": "a", "title": "b", "deadline": "c", "done": False}]
    save_assignments(path, old)

    def fail(self, target):
        raise OSError("диск недоступен")

    monkeypatch.setattr(Path, "replace", fail)

    with pytest.raises(StorageError):
        save_assignments(path, [])

    assert load_assignments(path) == old
    assert list(path.parent.iterdir()) == [path]


def test_default_storage_path(monkeypatch):
    monkeypatch.delenv(PATH_VARIABLE, raising=False)

    assert get_storage_path() == DEFAULT_PATH


def test_storage_path_from_environment(monkeypatch, tmp_path):
    monkeypatch.setenv(PATH_VARIABLE, str(tmp_path / "my.json"))

    assert get_storage_path() == tmp_path / "my.json"
