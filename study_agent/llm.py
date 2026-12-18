"""Работа с языковой моделью через API Chat Completions."""

from openai import OpenAI


class LLMError(Exception):
    """Ошибка обращения к языковой модели."""


class LLMClient:
    """Клиент для отправки запросов к LLM."""

    def __init__(self, client: OpenAI, model: str) -> None:
        """Инициализация клиента.

        :param client: Экземпляр OpenAI SDK.
        :param model: Идентификатор модели.
        """
        self._client = client
        self._model = model

    def ask(self, messages: list[dict]) -> str:
        """Отправить сообщения в LLM и вернуть текст ответа.

        :param messages: Список сообщений с ролями system/user/assistant.
        :raises LLMError: Если API не ответил или вернул пустой ответ.
        """
        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=messages,
            )
        except Exception as error:
            raise LLMError(f"не удалось получить ответ от модели: {error}") from error

        if not response.choices:
            raise LLMError("модель не вернула вариантов ответа")

        content = response.choices[0].message.content
        if content is None:
            raise LLMError("модель вернула пустой текст")

        return content
