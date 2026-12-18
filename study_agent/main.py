"""Точка входа: собирает клиентов и запускает агента."""

import os

from dotenv import load_dotenv
from openai import OpenAI

from study_agent.books import create_client
from study_agent.chat import ChatSession
from study_agent.cli import run_cli
from study_agent.llm import LLMClient


def build_chat_session() -> ChatSession | None:
    """Собрать сессию чата из окружения; None, если настройки не заданы."""
    load_dotenv()
    api_key = os.environ.get("LLM_API_KEY")
    base_url = os.environ.get("LLM_BASE_URL")
    model = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
    if not api_key or not base_url:
        return None
    client = OpenAI(api_key=api_key, base_url=base_url, timeout=30.0)
    return ChatSession(LLMClient(client=client, model=model))


def main() -> None:
    chat_session = build_chat_session()
    if chat_session is None:
        print("Чат недоступен: не заданы LLM_API_KEY и LLM_BASE_URL.")
    with create_client() as books_client:
        run_cli(books_client, chat_session)


if __name__ == "__main__":
    main()
