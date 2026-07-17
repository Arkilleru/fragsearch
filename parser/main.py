import argparse
import json
import sys
from pathlib import Path

from parser.models import extract_post
from parser.vk_client import fetch_wall_batch, resolve_owner_id

BATCH_SIZE = 100


def parse_domain(domain: str, output_dir: Path, limit: int | None) -> int:
    owner_id = resolve_owner_id(domain)
    print(f"[{domain}] owner_id={owner_id}", file=sys.stderr)

    output_path = output_dir / f"{domain}.jsonl"
    offset = 0
    total = None
    saved = 0

    with output_path.open("w", encoding="utf-8") as f:
        while total is None or offset < total:
            if limit is not None and saved >= limit:
                break

            batch = fetch_wall_batch(owner_id, offset, BATCH_SIZE)
            total = batch["count"]
            items = batch["items"]
            if not items:
                break

            for raw_post in items:
                post = extract_post(raw_post, domain, owner_id)
                if post is None:
                    continue
                f.write(json.dumps(post, ensure_ascii=False) + "\n")
                saved += 1

            offset += BATCH_SIZE
            print(f"[{domain}] {min(offset, total)}/{total} (сохранено {saved})", file=sys.stderr)

    print(f"[{domain}] сохранено постов: {saved} -> {output_path}", file=sys.stderr)
    return saved


def main():
    arg_parser = argparse.ArgumentParser(description="Парсинг постов из паблика(ов) VK через wall.get")
    arg_parser.add_argument("--domains", nargs="+", required=True, help="Домены пабликов VK, напр. igromania stopgameru")
    arg_parser.add_argument("--output", default="data/raw", help="Папка для сохранения .jsonl файлов")
    arg_parser.add_argument("--limit", type=int, default=5000, help="Макс. постов на паблик (0 = без лимита)")
    args = arg_parser.parse_args()

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    limit = None if args.limit == 0 else args.limit

    total_saved = 0
    for domain in args.domains:
        total_saved += parse_domain(domain, output_dir, limit)

    print(f"Всего сохранено постов: {total_saved}", file=sys.stderr)


if __name__ == "__main__":
    main()
