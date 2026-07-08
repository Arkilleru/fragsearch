from fastapi import FastAPI

from app.opensearch_client import get_client

app = FastAPI(title="FragSearch API")


@app.get("/health")
def health():
    client = get_client()
    cluster_health = client.cluster.health()
    return {"status": "ok", "opensearch": cluster_health["status"]}


@app.get("/search")
def search(query: str):
    raise NotImplementedError("будет реализовано в feature/search-api")


@app.get("/ask")
def ask(query: str):
    raise NotImplementedError("будет реализовано в feature/ask-rag")
