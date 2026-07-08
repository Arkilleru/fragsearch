import argparse
import json
import sys
from pathlib import Path

from opensearchpy.helpers import bulk

from indexer.config import settings
from indexer.mapping import INDEX_BODY
from indexer.opensearch_client import get_client
from indexer.postgres_client import ensure_schema, get_connection, sync_posts, upsert_public


def ensure_index(client, recreate: bool):
    exists = client.indices.exists(index=settings.opensearch_index)
    if exists and recreate:
        client.indices.delete(index=settings.opensearch_index)
        exists = False
    if not exists:
        client.indices.create(index=settings.opensearch_index, body=INDEX_BODY)
        print(f"Индекс {settings.opensearch_index} создан", file=sys.stderr)


def load_domain_posts(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def to_opensearch_actions(posts: list[dict]):
    for doc in posts:
        yield {
            "_index": settings.opensearch_index,
            "_id": doc["post_id"],
            "_source": doc,
        }


def main():
    arg_parser = argparse.ArgumentParser(description="Загрузка распарсенных постов VK в OpenSearch и Postgres")
    arg_parser.add_argument("--input", default="data/raw", help="Папка с .jsonl файлами")
    arg_parser.add_argument("--recreate", action="store_true", help="Пересоздать индекс OpenSearch перед загрузкой")
    args = arg_parser.parse_args()

    os_client = get_client()
    ensure_index(os_client, args.recreate)

    pg_conn = get_connection()
    ensure_schema(pg_conn)

    input_dir = Path(args.input)
    total_success, total_errors = 0, 0

    for path in sorted(input_dir.glob("*.jsonl")):
        posts = load_domain_posts(path)
        if not posts:
            continue

        domain = posts[0]["domain"]
        owner_id = posts[0]["owner_id"]

        public_id = upsert_public(pg_conn, domain, owner_id)
        sync_posts(pg_conn, public_id, posts)

        success, errors = bulk(os_client, to_opensearch_actions(posts), stats_only=False)
        total_success += success
        total_errors += len(errors)
        print(f"[{domain}] OpenSearch: {success} документов, Postgres: {len(posts)} строк", file=sys.stderr)

    pg_conn.close()

    os_client.indices.refresh(index=settings.opensearch_index)
    count = os_client.count(index=settings.opensearch_index)["count"]

    print(f"Загружено документов: {total_success}, ошибок: {total_errors}", file=sys.stderr)
    print(f"Всего в индексе {settings.opensearch_index}: {count}", file=sys.stderr)


if __name__ == "__main__":
    main()
