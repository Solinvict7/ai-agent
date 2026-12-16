"""Сохранение и загрузка заданий в JSON-файле."""

import json
import os
from contextlib import suppress
from pathlib import Path

DEFAULT_PATH = Path("data", "assignments.json")
PATH_VARIABLE = "STUDY_AGENT_DATA"
TEXT_FIELDS = ("subject", "title", "deadline")


class StorageError(Exception):
    """Хранилище не удалось прочитать или записать."""


def get_storage_path() -> Path:
    """Вернуть путь из переменной окружения или путь по умолчанию."""
    return Path(os.environ.get(PATH_VARIABLE) or DEFAULT_PATH)


def _is_assignment(item: object) -> bool:
    return (
        isinstance(item, dict)
        and all(isinstance(item.get(field), str) for field in TEXT_FIELDS)
        and isinstance(item.get("done"), bool)
    )


def load_assignments(path: Path) -> list[dict]:
    """Загрузить задания. Если файла ещё нет, вернуть пустой список."""
    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        return []
    except (OSError, ValueError) as error:
        raise StorageError(f"не удалось прочитать {path}: {error}") from error

    if not isinstance(data, list) or not all(map(_is_assignment, data)):
        raise StorageError(f"неверная структура данных в {path}")
    return data


def save_assignments(path: Path, assignments: list[dict]) -> None:
    """Записать задания во временный файл и заменить им основной."""
    temporary = path.with_name(path.name + ".tmp")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with temporary.open("w", encoding="utf-8") as file:
            json.dump(assignments, file, ensure_ascii=False, indent=4)
        temporary.replace(path)
    except (OSError, UnicodeError) as error:
        with suppress(OSError):
            temporary.unlink(missing_ok=True)
        raise StorageError(f"не удалось сохранить {path}: {error}") from error
