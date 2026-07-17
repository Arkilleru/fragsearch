# FragSearch

Поиск игровых новостей в пабликах VK на базе BM25/OpenSearch.

## Структура

```
fragsearch/
  parser/    # сбор постов из паблика(ов) VK через VK API
  indexer/   # загрузка документов в OpenSearch и Postgres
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
curl -sG "http://localhost:8000/search" --data-urlencode "query=новая игра" --data-urlencode "top_n=5" | python3 -m json.tool --no-ensure-ascii
```

(`-G --data-urlencode` — на некоторых версиях curl сырая кириллица прямо в URL даёт `curl: (3) URL rejected: Malformed input to a URL function`; так curl кодирует параметры сам. `--no-ensure-ascii` в `json.tool` — чтобы кириллица в ответе не превращалась в `\uXXXX`.)

Ответ: `{"query": "...", "total": <всего найдено>, "results": [{"post_id", "score", "text", "url", "date", "domain"}, ...]}`.

`GET /ask?query=...&top_n=5` — RAG: ищет топ-N постов (`top_n` 3-5), отдаёт LLM-суммаризацию по ним через Gemini API (`gemini-2.5-flash`). Промпт запрещает модели отвечать за пределами предоставленных документов.

Нужен бесплатный ключ [Google AI Studio](https://aistudio.google.com/apikey) в `.env` как `GEMINI_API_KEY`. Без ключа `/search` работает, `/ask` — нет.

```
curl -sG "http://localhost:8000/ask" --data-urlencode "query=новая игра" | python3 -m json.tool --no-ensure-ascii
```

Ответ: `{"query": "...", "answer": "...", "sources": ["url1", "url2", ...]}`.

## Документация

ER-диаграмма БД (Postgres, метаданные): [docs/er-diagram.md](docs/er-diagram.md) (Mermaid, рендерится в GitHub)

Отчёт по практике: [docs/report.pdf](docs/report.pdf).

Презентация для защиты: [docs/presentation.pdf](docs/presentation.pdf).

## Запись сценариев

Видео работы всех сценариев:

- [docs/up_container.mov](docs/up_container.mov) — полный цикл: `docker compose up` → парсинг
- [docs/search.mov](docs/search.mov) — `/search`: релевантная выдача, невалидный `top_n`, пустой результат
- [docs/ask.mov](docs/ask.mov) — `/ask`: суммаризация со ссылками, пустая выдача, документы не по теме
- [docs/sql.mov](docs/sql.mov) — SQL-запросы (`scripts/example_queries.sql`): JOIN/GROUP BY, подзапрос, JOIN трёх таблиц
