INDEX_BODY = {
    "settings": {
        "number_of_shards": 1,
        "number_of_replicas": 0,
        "similarity": {
            "default": {"type": "BM25"},
        },
    },
    "mappings": {
        "properties": {
            "post_id": {"type": "keyword"},
            "domain": {"type": "keyword"},
            "owner_id": {"type": "long"},
            "text": {"type": "text", "analyzer": "russian"},
            "date": {"type": "date"},
            "url": {"type": "keyword"},
            "attachments": {"type": "keyword"},
        }
    },
}
