"""HTTP API tests for TokenPress."""

from fastapi.testclient import TestClient

from app.main import app
from app.services.samples import PROMPT_SAMPLES, TEXT_SAMPLES

client = TestClient(app)


def test_health() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_prompt_samples_and_compression() -> None:
    samples = client.get("/api/samples/prompts")
    assert samples.status_code == 200
    assert len(samples.json()["samples"]) == 3
    response = client.post(
        "/api/compress/prompt",
        json={"text": PROMPT_SAMPLES["rag-context"]["text"], "target_ratio": 0.5},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["original_tokens"] > 0
    assert len(body["results"]) == 3


def test_text_benchmark_endpoint() -> None:
    response = client.post(
        "/api/benchmark/text",
        json={"text": TEXT_SAMPLES["prose"]["text"], "repeats": 2},
    )
    assert response.status_code == 200
    assert len(response.json()["results"]) == 4


def test_image_sample_and_compression() -> None:
    preview = client.get("/api/samples/images/spectrum")
    assert preview.status_code == 200
    assert preview.json()["preview"].startswith("data:image/png")
    response = client.post(
        "/api/compress/image",
        json={"sample_id": "terrain", "quality": 55, "rank": 16, "include_curves": False},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["width"] > 0
    assert len(body["results"]) == 4


def test_unknown_image_sample_returns_404() -> None:
    response = client.get("/api/samples/images/missing")
    assert response.status_code == 404
