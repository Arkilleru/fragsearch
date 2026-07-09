from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    opensearch_host: str = "localhost"
    opensearch_port: int = 9200
    opensearch_index: str = "vk_posts"
    gemini_api_key: str = ""


settings = Settings()
