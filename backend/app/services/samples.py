"""Built-in sample prompts, texts, and procedural image metadata."""

from __future__ import annotations

PROMPT_SAMPLES: dict[str, dict[str, str]] = {
    "rag-context": {
        "id": "rag-context",
        "title": "RAG Context",
        "description": "Retrieved passages about a payments platform, with repeated background and mixed relevance.",
        "text": """
Retrieved document set for query: "How does Helios Pay settle cross-border merchant payouts?"

Passage 1 — Product overview
Helios Pay is a fictional treasury platform that helps marketplaces settle merchant balances in 38 currencies. The platform was founded in 2018 and is headquartered in Lisbon. Helios Pay is a fictional treasury platform that helps marketplaces settle merchant balances in 38 currencies. Customers typically connect a ledger, a payout rail, and a compliance webhook before going live. The overview page also mentions that Helios Pay publishes a public status dashboard and a weekly changelog.

Passage 2 — Settlement window
Cross-border merchant payouts settle on a T+1 window when the destination corridor supports local clearing. For corridors that require correspondent banking, settlement can extend to T+2 or T+3. Helios Pay batches eligible payouts at 09:00, 13:00, and 17:00 UTC. Each batch is assigned a settlement_batch_id such as SB-20481. If a payout fails FX validation, the item is parked in the retry queue fx_hold and retried for up to 6 hours.

Passage 3 — Repeated overview
Helios Pay is a fictional treasury platform that helps marketplaces settle merchant balances in 38 currencies. The platform was founded in 2018 and is headquartered in Lisbon. Customers typically connect a ledger, a payout rail, and a compliance webhook before going live. This paragraph restates the product overview and does not add settlement rules.

Passage 4 — Fees and FX
The standard cross-border fee is 0.45% plus a 12 USD corridor charge. FX conversion uses the mid-market rate sampled at batch lock time, then applies a spread of 18 to 35 basis points depending on monthly volume. Merchants above 2,000,000 USD in monthly volume receive the 18 bps tier. Fee invoices are issued on the first business day of the following month.

Passage 5 — Incident notes
On 2026-03-12 the EUR to BRL corridor experienced delayed acknowledgements from partner bank Northline. 214 payouts were delayed by 41 minutes. No funds were lost. The root cause was a certificate rotation on the partner side. Helios Pay added a preflight certificate check called cert_probe to the payout worker.

Passage 6 — Irrelevant marketing
Helios Pay also sponsors a yearly design meetup and publishes essays about remote work. The Lisbon office has a rooftop garden. These details are unrelated to settlement timing, fees, or failure handling.

Passage 7 — API contract
To create a payout, clients POST /v2/payouts with merchant_id, amount_minor, currency, and destination_account. The response includes payout_id and status=queued. Webhook payout.settled is emitted after the correspondent bank confirms funds. Idempotency-Key is required and must be unique for 24 hours.
""".strip(),
    },
    "system-log": {
        "id": "system-log",
        "title": "System Log",
        "description": "Noisy application logs with repeated health checks and a few high-value error events.",
        "text": """
2026-04-18T08:00:01Z INFO api-gateway healthcheck ok latency_ms=12
2026-04-18T08:00:02Z INFO api-gateway healthcheck ok latency_ms=11
2026-04-18T08:00:03Z INFO api-gateway healthcheck ok latency_ms=13
2026-04-18T08:00:04Z INFO worker-pool heartbeat workers=8 queue_depth=0
2026-04-18T08:00:05Z INFO api-gateway healthcheck ok latency_ms=12
2026-04-18T08:01:11Z WARN checkout-service inventory_lookup slow sku=NX-4411 latency_ms=842
2026-04-18T08:01:12Z INFO api-gateway healthcheck ok latency_ms=12
2026-04-18T08:01:13Z INFO api-gateway healthcheck ok latency_ms=10
2026-04-18T08:02:44Z ERROR payment-adapter charge failed order_id=ord_91822 provider=stripe code=card_declined amount_minor=129900 currency=USD
2026-04-18T08:02:44Z ERROR payment-adapter stack=PaymentDeclinedError: issuer declined the card
2026-04-18T08:02:45Z INFO checkout-service order marked payment_failed order_id=ord_91822
2026-04-18T08:03:01Z INFO api-gateway healthcheck ok latency_ms=12
2026-04-18T08:03:02Z INFO api-gateway healthcheck ok latency_ms=12
2026-04-18T08:03:03Z INFO worker-pool heartbeat workers=8 queue_depth=1
2026-04-18T08:04:19Z ERROR inventory-service reserve failed sku=NX-4411 warehouse=eu-west-1 reason=oversell available=0 requested=2
2026-04-18T08:04:19Z WARN checkout-service compensating action released payment hold order_id=ord_91840
2026-04-18T08:04:20Z INFO api-gateway healthcheck ok latency_ms=14
2026-04-18T08:05:00Z INFO metrics flush counters=128 gauges=44
2026-04-18T08:05:01Z INFO api-gateway healthcheck ok latency_ms=11
2026-04-18T08:05:02Z INFO api-gateway healthcheck ok latency_ms=12
2026-04-18T08:06:33Z ERROR search-indexer bulk_write timeout index=catalog_v7 batch_id=bx-2201 docs=500 elapsed_ms=15000
2026-04-18T08:06:34Z WARN search-indexer retry scheduled batch_id=bx-2201 attempt=2 backoff_ms=2000
2026-04-18T08:07:01Z INFO api-gateway healthcheck ok latency_ms=12
2026-04-18T08:07:02Z INFO api-gateway healthcheck ok latency_ms=12
2026-04-18T08:08:10Z INFO deploy event service=checkout-service version=1.18.4 actor=ci-bot
""".strip(),
    },
    "research-abstract": {
        "id": "research-abstract",
        "title": "Research Paper Abstract",
        "description": "Academic prose with hedging, repeated claims, and measurable findings.",
        "text": """
Abstract. In this paper, we investigate the problem of context compression for retrieval-augmented generation. It is important to note that large language models remain sensitive to prompt length, and it is widely believed that shorter prompts can reduce inference cost. We propose SaliencePress, a two-stage compressor that first scores sentences with a TF-IDF salience model and then distills filler phrases while preserving named entities, numerals, and code identifiers.

We evaluate SaliencePress on three corpora: technical documentation, customer-support transcripts, and scientific abstracts. On the documentation corpus, SaliencePress reduces estimated tokens by 41.8% while retaining a TF-IDF cosine similarity of 0.91 against the source passages. On support transcripts, the token reduction is 37.2% with similarity 0.88. On scientific abstracts, which are already dense, the reduction is 22.5% with similarity 0.94.

It should be emphasized that the method does not require a neural encoder and therefore runs on CPU-only hardware. In order to measure downstream utility, we freeze a reader model and answer 600 questions using either the original or compressed context. Exact-match accuracy declines by 1.7 points on documentation and 2.4 points on support transcripts. We argue that this trade-off is acceptable for latency-sensitive assistants.

Related work has explored learned compressors such as autoencoder summarizers. Those systems can achieve higher compression, but they require GPU inference and additional training data. Our approach is complementary: it can serve as a deterministic preprocessor before a learned compressor. Future work will study multilingual sentence scoring and structure-aware retention for tables.

In conclusion, SaliencePress shows that classical information-retrieval features remain useful for prompt compression. The reference implementation is self-contained, deterministic, and suitable for offline evaluation.
""".strip(),
    },
}

TEXT_SAMPLES: dict[str, dict[str, str]] = {
    "json-events": {
        "id": "json-events",
        "title": "JSON Event Stream",
        "description": "Repeated structured events that lossless compressors handle well.",
        "text": "\n".join(
            [
                (
                    f'{{"ts":"2026-04-18T08:{i:02d}:00Z","service":"checkout",'
                    f'"event":"order_created","region":"eu-west-1","currency":"EUR","ok":true}}'
                )
                for i in range(40)
            ]
        ),
    },
    "prose": {
        "id": "prose",
        "title": "English Prose",
        "description": "Natural language with moderate redundancy.",
        "text": PROMPT_SAMPLES["research-abstract"]["text"],
    },
    "log-block": {
        "id": "log-block",
        "title": "Application Logs",
        "description": "Highly repetitive operational logs.",
        "text": PROMPT_SAMPLES["system-log"]["text"] + "\n" + PROMPT_SAMPLES["system-log"]["text"],
    },
}

IMAGE_SAMPLES: list[dict[str, str]] = [
    {
        "id": "spectrum",
        "title": "Frequency Spectrum",
        "description": "Color bars, chirps, and fine gratings that stress high-frequency codecs.",
    },
    {
        "id": "terrain",
        "title": "Procedural Terrain",
        "description": "Lit fractal terrain with noise, ridges, and atmospheric gradient.",
    },
    {
        "id": "blueprint",
        "title": "Technical Blueprint",
        "description": "Grid, circles, labels, and hairlines typical of diagram compression.",
    },
]


def list_prompt_samples() -> list[dict[str, str]]:
    """Return prompt sample metadata including full text."""
    return list(PROMPT_SAMPLES.values())


def list_text_samples() -> list[dict[str, str]]:
    """Return lossless-benchmark sample metadata including full text."""
    return list(TEXT_SAMPLES.values())


def list_image_samples() -> list[dict[str, str]]:
    """Return procedural image sample metadata."""
    return list(IMAGE_SAMPLES)
