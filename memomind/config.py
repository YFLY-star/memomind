"""Configuration management with environment variable support."""

from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

    mimo_api_key: str = ""
    mimo_api_base: str = "https://api.xiaomimimo.com/v1"
    mimo_model: str = "mimo-v2.5-pro"

    embedding_model: str = "BAAI/bge-small-zh-v1.5"

    knowledge_base_dir: str = "./knowledge"
    chroma_dir: str = "./chroma_data"

    max_context_tokens: int = 32000
    chunk_size: int = 512
    chunk_overlap: int = 64

    @property
    def knowledge_base_path(self) -> Path:
        return Path(self.knowledge_base_dir).resolve()

    @property
    def chroma_path(self) -> Path:
        return Path(self.chroma_dir).resolve()


settings = Settings()
