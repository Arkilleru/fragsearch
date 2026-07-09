# FragSearch

Поиск игровых новостей в пабликах VK на базе BM25/OpenSearch.

## Структура

```
fragsearch/
  parser/    # сбор постов из паблика(ов) VK через VK API
  indexer/   # чанкинг (опц.) + загрузка документов в OpenSearch и Postgres
  api/       # FastAPI: /search, /ask
  docs/      # ER-диаграмма, отчёт по практике
  scripts/   # запуск, наполнение БД
  docker-compose.yml
```

## Запуск

```
docker compose up -d --build
```

Поднимает:
- `opensearch` — полнотекстовый индекс, порт `9200`
- `opensearch-dashboards` — UI для OpenSearch, порт `5601`
- `postgres` — структурированные метаданные (паблики/посты/вложения), порт `5432`, схема из `scripts/schema.sql` накатывается автоматически при первом старте
- `api` — FastAPI-сервис, порт `8000`

Проверка: `curl http://localhost:8000/health`

## Индексатор

Загружает `data/raw/*.jsonl` (см. раздел «Парсер VK») в двух направлениях:
- **OpenSearch** — полный текст поста, индекс с BM25 и русским анализатором для поля `text`
- **Postgres** — метаданные (`publics` → `posts` → `post_attachments`, связи по FK), для JOIN/GROUP BY запросов, см. `scripts/example_queries.sql`

```
pip install -r indexer/requirements.txt
python -m indexer.main --recreate
```

`--recreate` — пересоздать индекс OpenSearch перед загрузкой (в Postgres данные всегда добавляются/обновляются по `post_id`, без пересоздания таблиц).

## API

`GET /search?query=...&top_n=10` — полнотекстовый поиск постов по BM25 (OpenSearch). `top_n` — от 1 до 50, по умолчанию 10.

```
curl "http://localhost:8000/search?query=новая игра&top_n=5"
```

Ответ: `{"query": "...", "total": <всего найдено>, "results": [{"post_id", "score", "text", "url", "date", "domain"}, ...]}`.
