import argparse
import json
import sys
from pathlib import Path

from opensearchpy.helpers import bulk

from indexer.config import settings
from indexer.mapping import INDEX_BODY
from indexer.opensearch_client import get_client


def ensure_index(client, recreate: bool):
    exists = client.indices.exists(index=settings.opensearch_index)
    if exists and recreate:
        client.indices.delete(index=settings.opensearch_index)
        exists = False
    if not exists:
        client.indices.create(index=settings.opensearch_index, body=INDEX_BODY)
        print(f"Индекс {settings.opensearch_index} создан", file=sys.stderr)


def load_documents(input_dir: Path):
    for path in sorted(input_dir.glob("*.jsonl")):
        with path.open(encoding="utf-8") as f:
            for line in f:
                doc = json.loads(line)
                yield {
                    "_index": settings.opensearch_index,
                    "_id": doc["post_id"],
                    "_source": doc,
                }


def main():
    arg_parser = argparse.ArgumentParser(description="Загрузка распарсенных постов VK в OpenSearch")
    arg_parser.add_argument("--input", default="data/raw", help="Папка с .jsonl файлами")
    arg_parser.add_argument("--recreate", action="store_true", help="Пересоздать индекс перед загрузкой")
    args = arg_parser.parse_args()

    client = get_client()
    ensure_index(client, args.recreate)

    input_dir = Path(args.input)
    success, errors = bulk(client, load_documents(input_dir), stats_only=False)

    client.indices.refresh(index=settings.opensearch_index)
    count = client.count(index=settings.opensearch_index)["count"]

    print(f"Загружено документов: {success}, ошибок: {len(errors)}", file=sys.stderr)
    print(f"Всего в индексе {settings.opensearch_index}: {count}", file=sys.stderr)


if __name__ == "__main__":
    main()
