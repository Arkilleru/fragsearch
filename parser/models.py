from datetime import datetime, timezone
from typing import Optional


def extract_post(raw_post: dict, domain: str, owner_id: int) -> Optional[dict]:
    text = raw_post.get("text", "")
    attachments = raw_post.get("attachments", [])

    if not text and raw_post.get("copy_history"):
        text = raw_post["copy_history"][0].get("text", "")
        attachments = attachments or raw_post["copy_history"][0].get("attachments", [])

    if not text and not attachments:
        return None

    post_id = raw_post["id"]
    return {
        "post_id": f"{domain}_{post_id}",
        "domain": domain,
        "owner_id": owner_id,
        "text": text,
        "date": datetime.fromtimestamp(raw_post["date"], tz=timezone.utc).isoformat(),
        "url": f"https://vk.com/wall{owner_id}_{post_id}",
        "attachments": [a.get("type") for a in attachments] if attachments else [],
    }
