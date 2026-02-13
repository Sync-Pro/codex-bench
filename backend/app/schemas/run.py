from datetime import datetime
from pydantic import BaseModel, Field


class ModelTarget(BaseModel):
    name: str
    platform: str = Field(description="chatgpt|claude|gemini|manual")
    url: str
    selectors: dict = Field(default_factory=dict)


class RunConfig(BaseModel):
    categories: list[str] = []
    difficulties: list[str] = []
    limit: int = 20
    retries: int = 2
    parallelism: int = 2
    randomize: bool = True
    consistency_checks: bool = True


class CreateRunRequest(BaseModel):
    model_targets: list[ModelTarget]
    config: RunConfig


class RunResponse(BaseModel):
    id: int
    created_at: datetime
    status: str
    aggregate_score: float | None


class ResultItem(BaseModel):
    model_name: str
    score: float
    confidence: float
    latency_ms: int
    ttfb_ms: int
    tokens_per_sec: float
