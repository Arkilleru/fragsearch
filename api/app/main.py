from fastapi import FastAPI, Query
from google import genai

from app.ask import ask_llm
from app.config import settings
from app.opensearch_client import get_client
from app.schemas import AskResponse, SearchResponse
from app.search import search_posts

app = FastAPI(title="FragSearch API")


@app.get("/health")
def health():
    client = get_client()
    cluster_health = client.cluster.health()
    return {"status": "ok", "opensearch": cluster_health["status"]}


@app.get("/search", response_model=SearchResponse)
def search(query: str, top_n: int = Query(10, ge=1, le=50)):
    client = get_client()
    return search_posts(client, query, top_n)


@app.get("/ask", response_model=AskResponse)
def ask(query: str, top_n: int = Query(5, ge=3, le=5)):
    os_client = get_client()
    search_result = search_posts(os_client, query, top_n)
    if not search_result.results:
        return AskResponse(query=query, answer="По вашему запросу ничего не найдено в базе.", sources=[])

    gemini_client = genai.Client(api_key=settings.gemini_api_key)
    answer = ask_llm(gemini_client, query, search_result.results)
    sources = [r.url for r in search_result.results]
    return AskResponse(query=query, answer=answer, sources=sources)
