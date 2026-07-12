CREATE TABLE IF NOT EXISTS publics (
    id SERIAL PRIMARY KEY,
    domain TEXT NOT NULL UNIQUE,
    owner_id BIGINT NOT NULL
);

CREATE TABLE IF NOT EXISTS posts (
    post_id TEXT PRIMARY KEY,
    public_id INTEGER NOT NULL REFERENCES publics(id) ON DELETE CASCADE,
    date TIMESTAMPTZ NOT NULL,
    url TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_posts_public_id ON posts(public_id);
CREATE INDEX IF NOT EXISTS idx_posts_date ON posts(date);

CREATE TABLE IF NOT EXISTS post_attachments (
    id SERIAL PRIMARY KEY,
    post_id TEXT NOT NULL REFERENCES posts(post_id) ON DELETE CASCADE,
    type TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_post_attachments_post_id ON post_attachments(post_id);
