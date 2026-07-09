from opensearchpy import OpenSearch

from app.config import settings
from app.schemas import SearchResponse, SearchResult


def search_posts(client: OpenSearch, query: str, top_n: int) -> SearchResponse:
    response = client.search(
        index=settings.opensearch_index,
        body={
            "query": {"match": {"text": query}},
            "size": top_n,
        },
    )
    hits = response["hits"]
    results = [
        SearchResult(
            post_id=hit["_source"]["post_id"],
            score=hit["_score"],
            text=hit["_source"]["text"],
            url=hit["_source"]["url"],
            date=hit["_source"]["date"],
            domain=hit["_source"]["domain"],
        )
        for hit in hits["hits"]
    ]
    return SearchResponse(query=query, total=hits["total"]["value"], results=results)
