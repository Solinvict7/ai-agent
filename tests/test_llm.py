from unittest.mock import Mock

import pytest

from study_agent.llm import LLMClient, LLMError


def test_ask_returns_content():
    """Тест: ask возвращает текст из ответа модели."""
    mock_client = Mock()
    mock_response = Mock()
    mock_response.choices = [Mock()]
    mock_response.choices[0].message.content = "Привет, студент!"
    mock_client.chat.completions.create.return_value = mock_response

    llm = LLMClient(client=mock_client, model="test-model")

    messages = [
        {"role": "system", "content": "Ты помощник."},
        {"role": "user", "content": "Привет"},
    ]

    result = llm.ask(messages)

    assert result == "Привет, студент!"
    mock_client.chat.completions.create.assert_called_once_with(
        model="test-model", messages=messages
    )


def test_ask_sends_system_and_history():
    """Тест: в запрос передаются system + user + assistant."""
    mock_client = Mock()
    mock_response = Mock()
    mock_response.choices = [Mock()]
    mock_response.choices[0].message.content = "Ответ"
    mock_client.chat.completions.create.return_value = mock_response

    llm = LLMClient(client=mock_client, model="test-model")

    messages = [
        {"role": "system", "content": "Ты помощник."},
        {"role": "user", "content": "Вопрос 1"},
        {"role": "assistant", "content": "Ответ 1"},
        {"role": "user", "content": "Вопрос 2"},
    ]

    llm.ask(messages)

    call_args = mock_client.chat.completions.create.call_args
    sent_messages = call_args.kwargs["messages"]

    assert sent_messages[0]["role"] == "system"
    assert sent_messages[1]["role"] == "user"
    assert sent_messages[1]["content"] == "Вопрос 1"
    assert sent_messages[2]["role"] == "assistant"
    assert sent_messages[2]["content"] == "Ответ 1"
    assert sent_messages[3]["role"] == "user"
    assert sent_messages[3]["content"] == "Вопрос 2"


def test_ask_raises_on_empty_choices():
    """Тест: пустой choices вызывает LLMError."""
    mock_client = Mock()
    mock_response = Mock()
    mock_response.choices = []
    mock_client.chat.completions.create.return_value = mock_response

    llm = LLMClient(client=mock_client, model="test-model")

    with pytest.raises(LLMError, match="не вернула вариантов"):
        llm.ask([{"role": "user", "content": "Привет"}])


def test_ask_raises_on_none_content():
    """Тест: None в content вызывает LLMError."""
    mock_client = Mock()
    mock_response = Mock()
    mock_response.choices = [Mock()]
    mock_response.choices[0].message.content = None
    mock_client.chat.completions.create.return_value = mock_response

    llm = LLMClient(client=mock_client, model="test-model")

    with pytest.raises(LLMError, match="пустой текст"):
        llm.ask([{"role": "user", "content": "Привет"}])


def test_ask_raises_on_api_error():
    """Тест: исключение API оборачивается в LLMError."""
    mock_client = Mock()
    mock_client.chat.completions.create.side_effect = Exception("Network error")

    llm = LLMClient(client=mock_client, model="test-model")

    with pytest.raises(LLMError, match="не удалось получить ответ"):
        llm.ask([{"role": "user", "content": "Привет"}])
