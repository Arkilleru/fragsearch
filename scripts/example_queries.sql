SELECT pub.domain, COUNT(*) AS posts_count
FROM posts p
JOIN publics pub ON pub.id = p.public_id
GROUP BY pub.domain
ORDER BY posts_count DESC;

SELECT domain
FROM publics
WHERE id IN (
    SELECT DISTINCT p.public_id
    FROM posts p
    JOIN post_attachments a ON a.post_id = p.post_id
);

SELECT pub.domain, a.type, COUNT(*) AS attachments_count
FROM post_attachments a
JOIN posts p ON p.post_id = a.post_id
JOIN publics pub ON pub.id = p.public_id
GROUP BY pub.domain, a.type
ORDER BY pub.domain, attachments_count DESC;
