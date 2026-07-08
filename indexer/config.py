from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    opensearch_host: str = "localhost"
    opensearch_port: int = 9200
    opensearch_index: str = "vk_posts"

    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "fragsearch"
    postgres_user: str = "fragsearch"
    postgres_password: str = "fragsearch"


settings = Settings()
