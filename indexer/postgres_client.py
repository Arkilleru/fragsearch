from pathlib import Path

import psycopg2
from psycopg2.extras import execute_values

from indexer.config import settings

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "scripts" / "schema.sql"


def get_connection():
    return psycopg2.connect(
        host=settings.postgres_host,
        port=settings.postgres_port,
        dbname=settings.postgres_db,
        user=settings.postgres_user,
        password=settings.postgres_password,
    )


def ensure_schema(conn):
    with conn.cursor() as cur:
        cur.execute(SCHEMA_PATH.read_text(encoding="utf-8"))
    conn.commit()


def upsert_public(conn, domain: str, owner_id: int) -> int:
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO publics (domain, owner_id) VALUES (%s, %s)
            ON CONFLICT (domain) DO UPDATE SET owner_id = EXCLUDED.owner_id
            RETURNING id
            """,
            (domain, owner_id),
        )
        public_id = cur.fetchone()[0]
    conn.commit()
    return public_id


def sync_posts(conn, public_id: int, posts: list[dict]):
    if not posts:
        return

    post_rows = [(p["post_id"], public_id, p["date"], p["url"]) for p in posts]
    post_ids = [p["post_id"] for p in posts]
    attachment_rows = [
        (p["post_id"], attachment_type)
        for p in posts
        for attachment_type in p.get("attachments", [])
    ]

    with conn.cursor() as cur:
        execute_values(
            cur,
            """
            INSERT INTO posts (post_id, public_id, date, url) VALUES %s
            ON CONFLICT (post_id) DO UPDATE SET date = EXCLUDED.date, url = EXCLUDED.url
            """,
            post_rows,
        )
        cur.execute("DELETE FROM post_attachments WHERE post_id = ANY(%s)", (post_ids,))
        if attachment_rows:
            execute_values(
                cur,
                "INSERT INTO post_attachments (post_id, type) VALUES %s",
                attachment_rows,
            )
    conn.commit()
