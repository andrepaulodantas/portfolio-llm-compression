"use client";

import { useMemo } from "react";
import { Metric } from "@/components/Metric";
import type { PromptCompressResponse, PromptSample } from "@/lib/types";

type PromptLabProps = {
  samples: PromptSample[];
  selectedSample: string;
  text: string;
  targetRatio: number;
  loading: boolean;
  result: PromptCompressResponse | null;
  onSample: (id: string) => void;
  onText: (value: string) => void;
  onRatio: (value: number) => void;
  onRun: () => void;
};

export function PromptLab({
  samples,
  selectedSample,
  text,
  targetRatio,
  loading,
  result,
  onSample,
  onText,
  onRatio,
  onRun,
}: PromptLabProps) {
  const best = useMemo(() => {
    if (!result) return null;
    return [...result.results].sort(
      (a, b) => b.metrics.token_reduction_pct - a.metrics.token_reduction_pct,
    )[0];
  }, [result]);

  return (
    <section className="space-y-4">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs uppercase tracking-[0.2em] text-[var(--copper)]">Lab 01</p>
          <h2 className="mt-1 text-2xl font-semibold">Prompt & Context Compression</h2>
          <p className="mt-2 max-w-3xl text-sm leading-6 text-[var(--muted)]">
            Compare extractive salience pruning, token-aware distillation, and key-fact compaction
            with live BPE-style token counts, cost estimates, and TF-IDF retention.
          </p>
        </div>
        <button
          type="button"
          onClick={onRun}
          disabled={loading || !text.trim()}
          className="rounded-full bg-[var(--copper)] px-5 py-2.5 text-sm font-semibold text-[#1a110b] disabled:opacity-50"
        >
          {loading ? "Compressing…" : "Run strategies"}
        </button>
      </div>

      <div className="grid gap-3 md:grid-cols-3">
        {samples.map((sample) => (
          <button
            key={sample.id}
            type="button"
            onClick={() => onSample(sample.id)}
            className={`rounded-2xl border px-4 py-3 text-left transition ${
              selectedSample === sample.id
                ? "border-[var(--copper)] bg-[rgba(224,138,79,0.12)]"
                : "border-white/8 bg-white/3 hover:border-white/20"
            }`}
          >
            <div className="font-medium">{sample.title}</div>
            <div className="mt-1 text-xs leading-5 text-[var(--muted)]">{sample.description}</div>
          </button>
        ))}
      </div>

      <div className="grid gap-3 md:grid-cols-[1fr_auto] md:items-center">
        <label className="block rounded-2xl border border-white/8 bg-[var(--panel)] px-4 py-3">
          <div className="mb-2 flex items-center justify-between text-xs uppercase tracking-[0.16em] text-[var(--muted)]">
            <span>Target keep ratio</span>
            <span className="font-mono text-[var(--gold)]">{Math.round(targetRatio * 100)}%</span>
          </div>
          <input
            type="range"
            min={0.2}
            max={0.9}
            step={0.05}
            value={targetRatio}
            onChange={(event) => onRatio(Number(event.target.value))}
            className="w-full accent-[var(--copper)]"
          />
        </label>
        <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
          <Metric label="Original tokens" value={result ? String(result.original_tokens) : "—"} />
          <Metric
            label="Best reduction"
            value={best ? `${best.metrics.token_reduction_pct.toFixed(1)}%` : "—"}
            hint={best?.strategy.name}
            accent="copper"
          />
          <Metric
            label="Best retention"
            value={
              result
                ? Math.max(...result.results.map((item) => item.metrics.semantic_retention)).toFixed(3)
                : "—"
            }
            accent="teal"
          />
          <Metric
            label="Price basis"
            value={result ? `$${result.reference_usd_per_million_tokens}/1M` : "$2.50/1M"}
            hint="GPT-4o-class input"
            accent="gold"
          />
        </div>
      </div>

      <div className="grid gap-4 xl:grid-cols-3">
        {(result?.results ?? []).map((item) => (
          <article key={item.strategy.id} className="rounded-2xl border border-white/8 bg-[var(--panel)] p-4">
            <h3 className="text-lg font-semibold">{item.strategy.name}</h3>
            <div className="mt-3 grid grid-cols-2 gap-2">
              <Metric label="Tokens" value={`${item.metrics.compressed_tokens}`} accent="ice" />
              <Metric
                label="Reduction"
                value={`${item.metrics.token_reduction_pct.toFixed(1)}%`}
                accent="copper"
              />
              <Metric
                label="Retention"
                value={item.metrics.semantic_retention.toFixed(3)}
                accent="teal"
              />
              <Metric
                label="Latency"
                value={`${item.metrics.latency_ms.toFixed(1)} ms`}
                accent="gold"
              />
            </div>
            <p className="mt-3 text-xs text-[var(--muted)]">
              Saves ${item.metrics.cost_savings_usd_per_1k_requests.toFixed(4)} per 1,000 requests
            </p>
            <pre className="mt-3 max-h-28 overflow-auto whitespace-pre-wrap rounded-xl bg-[#10161d] p-3 font-mono text-[12px] leading-5 text-[var(--ice)]">
              {item.compressed_text}
            </pre>
          </article>
        ))}
      </div>

      <label className="block">
        <span className="mb-2 block text-xs uppercase tracking-[0.16em] text-[var(--muted)]">
          Source prompt
        </span>
        <textarea
          value={text}
          onChange={(event) => onText(event.target.value)}
          rows={8}
          className="w-full rounded-2xl border border-white/10 bg-[#10161d] px-4 py-3 font-mono text-[13px] leading-6 text-[var(--ice)] outline-none focus:border-[var(--copper)]"
        />
      </label>
    </section>
  );
}
