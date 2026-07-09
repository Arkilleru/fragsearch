from google import genai
from google.genai import types

from app.schemas import SearchResult

MODEL = "gemini-2.5-flash"

SYSTEM_INSTRUCTION = (
    "Ты отвечаешь на вопрос пользователя только на основе документов ниже "
    "(посты паблика VK об играх). Если документы не отвечают на запрос "
    "пользователя — прямо скажи об этом и не придумывай ответ. Не используй "
    "знания за пределами предоставленных документов. Отвечай на русском."
)


def build_context(results: list[SearchResult]) -> str:
    parts = [f"[{i}] {r.url}\n{r.text}" for i, r in enumerate(results, start=1)]
    return "\n\n".join(parts)


def ask_llm(client: genai.Client, query: str, results: list[SearchResult]) -> str:
    context = build_context(results)
    response = client.models.generate_content(
        model=MODEL,
        contents=f"Документы:\n\n{context}\n\nВопрос пользователя: {query}",
        config=types.GenerateContentConfig(system_instruction=SYSTEM_INSTRUCTION),
    )
    return response.text
