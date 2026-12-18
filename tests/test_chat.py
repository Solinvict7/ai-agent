from unittest.mock import Mock

from study_agent.chat import SYSTEM_PROMPT, ChatSession
from study_agent.llm import LLMClient, LLMError


def test_chat_session_initializes_with_system_prompt():
    """Тест: сессия начинается с системного промпта."""
    mock_llm = Mock(spec=LLMClient)
    session = ChatSession(mock_llm)

    assert len(session._messages) == 1
    assert session._messages[0]["role"] == "system"
    assert session._messages[0]["content"] == SYSTEM_PROMPT


def test_chat_clear_keeps_system_prompt():
    """Тест: /clear очищает историю, но оставляет system."""
    mock_llm = Mock(spec=LLMClient)
    session = ChatSession(mock_llm)

    # Добавляем сообщения в историю
    session._messages.append({"role": "user", "content": "Привет"})
    session._messages.append({"role": "assistant", "content": "Здравствуйте"})

    session._clear()

    assert len(session._messages) == 1
    assert session._messages[0]["role"] == "system"


def test_chat_preserves_history_on_error(monkeypatch):
    """Тест: при ошибке API история не обновляется."""
    mock_llm = Mock(spec=LLMClient)
    mock_llm.ask.side_effect = LLMError("API error")

    session = ChatSession(mock_llm)
    initial_len = len(session._messages)

    # Эмулируем ввод
    inputs = ["Тестовый вопрос", "/exit"]
    input_iter = iter(inputs)
    monkeypatch.setattr("builtins.input", lambda _: next(input_iter))
    monkeypatch.setattr("builtins.print", lambda *args, **kwargs: None)

    session.run()

    # История не должна была измениться
    assert len(session._messages) == initial_len


def test_chat_updates_history_on_success(monkeypatch):
    """Тест: при успешном ответе история обновляется."""
    mock_llm = Mock(spec=LLMClient)
    mock_llm.ask.return_value = "Ответ модели"

    session = ChatSession(mock_llm)

    inputs = ["Вопрос", "/exit"]
    input_iter = iter(inputs)
    monkeypatch.setattr("builtins.input", lambda _: next(input_iter))
    monkeypatch.setattr("builtins.print", lambda *args, **kwargs: None)

    session.run()

    assert len(session._messages) == 3  # system + user + assistant
    assert session._messages[1]["role"] == "user"
    assert session._messages[1]["content"] == "Вопрос"
    assert session._messages[2]["role"] == "assistant"
    assert session._messages[2]["content"] == "Ответ модели"
