"""Сессия чата с языковой моделью: история реплик и служебные команды."""

from study_agent.llm import LLMClient, LLMError

# Системный промпт задаёт роль помощника по учёбе.
# Он уходит первым сообщением в каждом запросе к модели.
SYSTEM_PROMPT = """Ты помощник студента по учёбе.

Помогай организовывать учебные задачи, объясняй темы,
давай советы по подготовке к зачётам и экзаменам.

Правила:
- Общайся на русском языке.
- Отвечай кратко и понятно.
- Если запрос неоднозначен, задай уточняющий вопрос.
- Не выдумывай информацию о существующих задачах пользователя.
- Не утверждай, что выполнил действие, если приложение его не выполняло.
"""


class ChatSession:
    """Хранит историю диалога и общается с моделью."""

    def __init__(self, llm_client: LLMClient) -> None:
        # История живёт только в памяти и начинается с системного промпта.
        self._llm_client = llm_client
        self._messages: list[dict] = [{"role": "system", "content": SYSTEM_PROMPT}]

    def _clear(self) -> None:
        """Сбросить историю до одного системного промпта."""
        self._messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    def run(self) -> None:
        """Цикл диалога: /clear чистит историю, /exit возвращает в меню."""
        print("Чат запущен. Введите /clear для очистки истории или /exit для выхода.")

        while True:
            try:
                prompt = input("> ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nВыход из чата.")
                break

            # Служебные команды обрабатываем сами, без запроса к модели.
            if prompt == "/exit":
                break

            if prompt == "/clear":
                self._clear()
                print("История чата очищена.")
                continue

            # Пустые реплики модели не отправляем.
            if not prompt:
                continue

            # К накопленной истории добавляем новый вопрос пользователя.
            request_messages = [
                *self._messages,
                {"role": "user", "content": prompt},
            ]

            try:
                response = self._llm_client.ask(request_messages)
            except LLMError as error:
                # При сбое API историю не трогаем, чтобы не потерять контекст.
                print(f"Ошибка: {error}.")
                continue

            # В историю попадают и вопрос пользователя, и ответ модели.
            self._messages.append({"role": "user", "content": prompt})
            self._messages.append({"role": "assistant", "content": response})

            print(response)
