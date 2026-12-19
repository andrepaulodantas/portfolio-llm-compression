# TokenPress

TokenPress is an interactive compression studio for LLM prompts, lossless text codecs, and image quality analysis. It is a CPU-only portfolio project by **André Paulo Dantas de Araújo**. The stack is a FastAPI backend and a Next.js App Router frontend. Every algorithm runs locally, with no API keys and no model downloads.

![TokenPress dashboard with live prompt compression results](docs/screenshot.png)

## What it does

TokenPress has three labs:

1. **Prompt and context compression.** Built-in samples cover RAG context, system logs, and a research abstract. Custom text is also supported. Three strategies run side by side:
   - Extractive salience pruning with TF-IDF sentence scoring and a configurable keep ratio
   - Token-aware stopword and filler distillation that preserves entities, numbers, identifiers, and structure
   - Structured key-fact compaction with deduplication and clause rewriting
2. **Lossless text compression benchmark.** `zlib`, `gzip`, `bz2`, and `lzma` are measured on the same UTF-8 payload.
3. **Image compression and quality lab.** Procedural test images and uploads are compared with JPEG, WebP, PNG, and SVD low-rank reconstruction.

Live prompt metrics include original versus compressed BPE-style token counts, token reduction, estimated cost savings, latency, and TF-IDF cosine retention. Image metrics include file-size reduction, compression ratio, PSNR, SSIM, and rate-distortion curves.

## Architecture

```mermaid
flowchart LR
  Browser["Next.js studio<br/>App Router + TypeScript"] -->|REST| API["FastAPI"]
  API --> Prompt["Prompt compression<br/>salience / distill / compact"]
  API --> Text["Lossless codecs<br/>zlib gzip bz2 lzma"]
  API --> Image["Image lab<br/>Pillow + NumPy SVD"]
  Prompt --> Metrics["Tokens, cost, retention"]
  Text --> Bench["Ratio, bpc, throughput"]
  Image --> Quality["PSNR, SSIM, previews"]
```

The repository is split by concern:

- `backend/app/api` — HTTP routes and schemas
- `backend/app/services` — compression and benchmark logic
- `backend/app/core` — tokenizer, similarity, and settings
- `frontend/src/components` — studio UI
- `frontend/src/lib` — typed API client

## API endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/health` | Liveness probe |
| `GET` | `/api/samples/prompts` | Built-in prompt samples |
| `GET` | `/api/samples/texts` | Built-in lossless text samples |
| `GET` | `/api/samples/images` | Procedural image metadata |
| `GET` | `/api/samples/images/{sample_id}` | Procedural image preview |
| `GET` | `/api/strategies` | Strategy and codec catalog |
| `POST` | `/api/compress/prompt` | Run prompt compression strategies |
| `POST` | `/api/benchmark/text` | Run lossless text benchmarks |
| `POST` | `/api/compress/image` | Compress a built-in sample image |
| `POST` | `/api/compress/image/upload` | Compress an uploaded image |

Interactive OpenAPI docs are available at `http://localhost:8000/docs`.

## Local setup

Requirements: Python 3.11+, Node.js 22+, and npm.

```bash
./scripts/start.sh
```

The startup script creates `backend/.venv`, installs backend and frontend dependencies, then serves:

- UI: [http://localhost:3000](http://localhost:3000)
- API: [http://localhost:8000](http://localhost:8000)

Docker Compose is also supported:

```bash
docker compose up --build
```

## Tests

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/pytest

cd ../frontend
npm ci
npm run lint
npm run build
```

GitHub Actions runs the same backend `pytest` suite plus frontend lint and production build.

## Benchmark highlights

These figures come from a local CPU run of the built-in samples:

| Lab | Sample | Result |
| --- | --- | --- |
| Prompt compression | RAG Context, 846 estimated tokens | Key-fact compaction kept 391 tokens (**53.8%** reduction) with 0.706 TF-IDF retention |
| Prompt compression | RAG Context | Stopword distillation retained **0.829** similarity while cutting 15.4% of tokens |
| Lossless text | JSON event stream, 4,919 bytes | `zlib` won at **234 bytes** and a **21.02×** ratio |
| Image lab | Frequency spectrum, JPEG quality 60 | **87.1%** smaller than the PNG original, PSNR **28.63 dB**, SSIM **0.966** |
| Image lab | Frequency spectrum, WebP quality 60 | PSNR **29.1 dB**, SSIM **0.969** |

Cost estimates use a reference price of **$2.50 per million input tokens**. Token counts are produced by an offline BPE-style estimator, so they approximate production tokenizer counts rather than matching a vendor vocabulary exactly.

## Design notes

- The backend is isolated in `backend/.venv`. Global package installs are not required.
- Image SVD reports factor storage for the truncated matrices, which can exceed a tightly packed PNG at high rank. That is expected and visible in the ratio metric.
- The studio is English-only and designed to run on a laptop CPU.
