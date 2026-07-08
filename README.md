# FragSearch

Поиск игровых новостей в пабликах VK на базе BM25/OpenSearch.

## Структура

```
fragsearch/
  parser/    # сбор постов из паблика(ов) VK через VK API
  indexer/   # чанкинг (опц.) + загрузка документов в OpenSearch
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
- `opensearch` — БД/индекс, порт `9200`
- `opensearch-dashboards` — UI для OpenSearch, порт `5601`
- `api` — FastAPI-сервис, порт `8000`

Проверка: `curl http://localhost:8000/health`

## Индексатор

Загружает `data/raw/*.jsonl` (см. раздел «Парсер VK») в индекс OpenSearch с BM25 и русским анализатором для поля `text`.

```
pip install -r indexer/requirements.txt
python -m indexer.main --recreate
```

`--recreate` — пересоздать индекс перед загрузкой (иначе документы добавляются/обновляются по `post_id`).
