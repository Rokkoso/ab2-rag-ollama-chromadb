from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
    ollama_base_url: str = "http://localhost:11434"
    ollama_chat_model: str = "qwen3:4b"
    ollama_embed_model: str = "nomic-embed-text"
    ollama_think: str = "false"  # true | false | auto
    chroma_path: str = ".chroma"
    chroma_collection: str = "lab2_knowledge"
    chunk_size: int = 400
    chunk_overlap: int = 80
    top_k: int = 3


@lru_cache
def get_settings() -> Settings:
    return Settings()
