# ER-диаграмма

Схема соответствует `scripts/schema.sql`. Хранение — PostgreSQL, отвечает за
структурированные метаданные и связи (JOIN/GROUP BY/подзапросы —
`scripts/example_queries.sql`). Полный текст постов и полнотекстовый
поиск (BM25) живут отдельно, в OpenSearch — там документы связаны с этой
схемой только по значению `posts.post_id`.

## Сущности и связи

- **publics** (паблик VK) 1&nbsp;:&nbsp;N **posts** — один паблик содержит много постов, у каждого поста ровно один паблик.
- **posts** (пост) 1&nbsp;:&nbsp;N **post_attachments** — у одного поста может быть 0 или больше вложений (фото/видео/ссылка/...), каждое вложение принадлежит ровно одному посту.

## Диаграмма

```mermaid
erDiagram
    PUBLICS ||--o{ POSTS : "публикует"
    POSTS ||--o{ POST_ATTACHMENTS : "содержит"

    PUBLICS {
        serial id PK
        text domain UK "домен вида vk.com/domain"
        bigint owner_id "ID группы VK (owner_id для wall.get)"
    }

    POSTS {
        text post_id PK "domain_id поста, общий ключ с документом в OpenSearch"
        int public_id FK "-> publics.id"
        timestamptz date
        text url "ссылка на пост VK"
    }

    POST_ATTACHMENTS {
        serial id PK
        text post_id FK "-> posts.post_id"
        text type "photo / video / link / doc / audio / poll"
    }
```

## PK / FK

| Таблица | PK | FK | Каскад |
|---|---|---|---|
| `publics` | `id` | — | — |
| `posts` | `post_id` | `public_id` → `publics.id` | `ON DELETE CASCADE` |
| `post_attachments` | `id` | `post_id` → `posts.post_id` | `ON DELETE CASCADE` |
