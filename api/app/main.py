from fastapi import FastAPI, Query

from app.opensearch_client import get_client
from app.schemas import SearchResponse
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


@app.get("/ask")
def ask(query: str):
    raise NotImplementedError("будет реализовано в feature/ask-rag")
