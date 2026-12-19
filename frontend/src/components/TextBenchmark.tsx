"use client";

import { BarChart } from "@/components/BarChart";
import { Metric } from "@/components/Metric";
import type { TextBenchmarkResponse, TextSample } from "@/lib/types";

type TextBenchmarkProps = {
  samples: TextSample[];
  selectedSample: string;
  text: string;
  loading: boolean;
  result: TextBenchmarkResponse | null;
  onSample: (id: string) => void;
  onText: (value: string) => void;
  onRun: () => void;
};

export function TextBenchmark({
  samples,
  selectedSample,
  text,
  loading,
  result,
  onSample,
  onText,
  onRun,
}: TextBenchmarkProps) {
  return (
    <section className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs uppercase tracking-[0.2em] text-[var(--teal)]">Lab 02</p>
          <h2 className="mt-1 text-2xl font-semibold">Lossless Text Compression Benchmark</h2>
          <p className="mt-2 max-w-3xl text-sm leading-6 text-[var(--muted)]">
            zlib, gzip, bz2, and lzma are measured on the same UTF-8 payload with ratio, bits per
            character, and encode/decode throughput.
          </p>
        </div>
        <button
          type="button"
          onClick={onRun}
          disabled={loading || !text.trim()}
          className="rounded-full bg-[var(--teal)] px-5 py-2.5 text-sm font-semibold text-[#06221d] disabled:opacity-50"
        >
          {loading ? "Benchmarking…" : "Run codecs"}
        </button>
      </div>

      <div className="grid gap-3 md:grid-cols-3">
        {samples.map((sample) => (
          <button
            key={sample.id}
            type="button"
            onClick={() => onSample(sample.id)}
            className={`rounded-2xl border px-4 py-3 text-left ${
              selectedSample === sample.id
                ? "border-[var(--teal)] bg-[rgba(62,198,176,0.12)]"
                : "border-white/8 bg-white/3"
            }`}
          >
            <div className="font-medium">{sample.title}</div>
            <div className="mt-1 text-xs leading-5 text-[var(--muted)]">{sample.description}</div>
          </button>
        ))}
      </div>

      <textarea
        value={text}
        onChange={(event) => onText(event.target.value)}
        rows={5}
        className="w-full rounded-2xl border border-white/10 bg-[#10161d] px-4 py-3 font-mono text-[13px] leading-6 text-[var(--ice)] outline-none focus:border-[var(--teal)]"
      />

      {result ? (
        <>
          <div className="grid gap-3 md:grid-cols-4">
            <Metric label="Original bytes" value={String(result.original_bytes)} />
            <Metric label="Characters" value={String(result.original_chars)} />
            <Metric label="Winner" value={result.winner ?? "—"} accent="teal" />
            <Metric
              label="Best ratio"
              value={`${Math.max(...result.results.map((item) => item.compression_ratio)).toFixed(2)}×`}
              accent="gold"
            />
          </div>
          <div className="grid gap-4 lg:grid-cols-[0.9fr_1.1fr]">
            <div className="rounded-2xl border border-white/8 bg-[var(--panel)] p-4">
              <h3 className="mb-4 text-sm uppercase tracking-[0.16em] text-[var(--muted)]">
                Compressed size
              </h3>
              <BarChart
                color="var(--teal)"
                items={result.results.map((item) => ({
                  label: item.codec,
                  value: item.compressed_bytes,
                  display: `${item.compressed_bytes} B`,
                }))}
              />
            </div>
            <div className="overflow-x-auto rounded-2xl border border-white/8 bg-[var(--panel)]">
              <table className="min-w-full text-left text-sm">
                <thead className="text-xs uppercase tracking-[0.14em] text-[var(--muted)]">
                  <tr>
                    <th className="px-4 py-3">Codec</th>
                    <th className="px-4 py-3">Bytes</th>
                    <th className="px-4 py-3">Ratio</th>
                    <th className="px-4 py-3">bpc</th>
                    <th className="px-4 py-3">Encode</th>
                    <th className="px-4 py-3">Decode</th>
                  </tr>
                </thead>
                <tbody>
                  {result.results.map((item) => (
                    <tr key={item.codec} className="border-t border-white/8">
                      <td className="px-4 py-3 font-medium uppercase">{item.codec}</td>
                      <td className="px-4 py-3 font-mono">{item.compressed_bytes}</td>
                      <td className="px-4 py-3 font-mono">{item.compression_ratio.toFixed(2)}×</td>
                      <td className="px-4 py-3 font-mono">{item.bits_per_character.toFixed(2)}</td>
                      <td className="px-4 py-3 font-mono">{item.encode_mib_s.toFixed(1)} MiB/s</td>
                      <td className="px-4 py-3 font-mono">{item.decode_mib_s.toFixed(1)} MiB/s</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      ) : null}
    </section>
  );
}
