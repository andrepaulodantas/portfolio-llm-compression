"""Runtime configuration for the TokenPress API."""

from pydantic import BaseModel, Field


class Settings(BaseModel):
    """Application settings loaded from defaults suitable for local CPU runs."""

    app_name: str = "TokenPress"
    api_prefix: str = "/api"
    cors_origins: list[str] = Field(
        default_factory=lambda: [
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:3001",
            "http://127.0.0.1:3001",
        ]
    )
    max_text_chars: int = 80_000
    max_image_bytes: int = 4_000_000
    max_image_side: int = 768
    reference_usd_per_million_tokens: float = 2.50
    default_request_volume: int = 1_000


settings = Settings()
