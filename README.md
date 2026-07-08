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
