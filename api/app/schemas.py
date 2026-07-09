from pydantic import BaseModel


class SearchResult(BaseModel):
    post_id: str
    score: float
    text: str
    url: str
    date: str
    domain: str


class SearchResponse(BaseModel):
    query: str
    total: int
    results: list[SearchResult]


class AskResponse(BaseModel):
    query: str
    answer: str
    sources: list[str]
