"use client";

import { Metric } from "@/components/Metric";
import { RateChart } from "@/components/RateChart";
import type { ImageCompressResponse, ImageSample } from "@/lib/types";

type ImageLabProps = {
  samples: ImageSample[];
  selectedSample: string;
  quality: number;
  rank: number;
  loading: boolean;
  result: ImageCompressResponse | null;
  selectedCodec: string;
  onSample: (id: string) => void;
  onQuality: (value: number) => void;
  onRank: (value: number) => void;
  onCodec: (codec: string) => void;
  onRun: () => void;
  onUpload: (file: File) => void;
};

export function ImageLab({
  samples,
  selectedSample,
  quality,
  rank,
  loading,
  result,
  selectedCodec,
  onSample,
  onQuality,
  onRank,
  onCodec,
  onRun,
  onUpload,
}: ImageLabProps) {
  const active = result?.results.find((item) => item.codec === selectedCodec) ?? result?.results[0];

  return (
    <section className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs uppercase tracking-[0.2em] text-[var(--gold)]">Lab 03</p>
          <h2 className="mt-1 text-2xl font-semibold">Image Compression & Quality Lab</h2>
          <p className="mt-2 max-w-3xl text-sm leading-6 text-[var(--muted)]">
            Procedural test images and uploads are compared with JPEG, WebP, PNG, and SVD low-rank
            reconstruction using PSNR, SSIM, and rate-distortion curves.
          </p>
        </div>
        <button
          type="button"
          onClick={onRun}
          disabled={loading}
          className="rounded-full bg-[var(--gold)] px-5 py-2.5 text-sm font-semibold text-[#241c08] disabled:opacity-50"
        >
          {loading ? "Rendering…" : "Compress image"}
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
                ? "border-[var(--gold)] bg-[rgba(230,195,106,0.12)]"
                : "border-white/8 bg-white/3"
            }`}
          >
            <div className="font-medium">{sample.title}</div>
            <div className="mt-1 text-xs leading-5 text-[var(--muted)]">{sample.description}</div>
          </button>
        ))}
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        <label className="rounded-2xl border border-white/8 bg-[var(--panel)] p-4">
          <div className="mb-2 flex justify-between text-xs uppercase tracking-[0.16em] text-[var(--muted)]">
            <span>JPEG / WebP quality</span>
            <span className="font-mono text-[var(--gold)]">{quality}</span>
          </div>
          <input
            type="range"
            min={10}
            max={95}
            value={quality}
            onChange={(event) => onQuality(Number(event.target.value))}
            className="w-full accent-[var(--gold)]"
          />
        </label>
        <label className="rounded-2xl border border-white/8 bg-[var(--panel)] p-4">
          <div className="mb-2 flex justify-between text-xs uppercase tracking-[0.16em] text-[var(--muted)]">
            <span>SVD rank</span>
            <span className="font-mono text-[var(--gold)]">{rank}</span>
          </div>
          <input
            type="range"
            min={4}
            max={80}
            value={rank}
            onChange={(event) => onRank(Number(event.target.value))}
            className="w-full accent-[var(--gold)]"
          />
        </label>
        <label className="flex cursor-pointer flex-col justify-center rounded-2xl border border-dashed border-white/15 bg-[var(--panel)] p-4 text-sm text-[var(--muted)]">
          Upload a custom image
          <input
            type="file"
            accept="image/png,image/jpeg,image/webp"
            className="mt-2 text-xs"
            onChange={(event) => {
              const file = event.target.files?.[0];
              if (file) onUpload(file);
            }}
          />
        </label>
      </div>

      {result && active ? (
        <>
          <div className="grid gap-3 md:grid-cols-4">
            <Metric label="Original PNG" value={`${result.original_bytes} B`} />
            <Metric label="Active codec" value={active.label} accent="gold" />
            <Metric label="PSNR" value={`${active.psnr_db.toFixed(2)} dB`} accent="teal" />
            <Metric label="SSIM" value={active.ssim.toFixed(4)} accent="copper" />
          </div>
          <div className="grid gap-4 lg:grid-cols-2">
            <figure className="rounded-2xl border border-white/8 bg-[var(--panel)] p-3">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={result.original_preview} alt="Original sample" className="w-full rounded-xl" />
              <figcaption className="mt-2 text-xs uppercase tracking-[0.16em] text-[var(--muted)]">
                Original · {result.width}×{result.height}
              </figcaption>
            </figure>
            <figure className="rounded-2xl border border-white/8 bg-[var(--panel)] p-3">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={active.preview} alt={`${active.label} preview`} className="w-full rounded-xl" />
              <figcaption className="mt-2 text-xs uppercase tracking-[0.16em] text-[var(--muted)]">
                {active.label} · {active.compressed_bytes} B · {active.reduction_pct.toFixed(1)}% size change
              </figcaption>
            </figure>
          </div>
          <div className="grid gap-3 md:grid-cols-4">
            {result.results.map((item) => (
              <button
                key={item.codec}
                type="button"
                onClick={() => onCodec(item.codec)}
                className={`rounded-2xl border p-3 text-left ${
                  selectedCodec === item.codec
                    ? "border-[var(--gold)] bg-[rgba(230,195,106,0.1)]"
                    : "border-white/8 bg-white/3"
                }`}
              >
                <div className="font-medium">{item.label}</div>
                <div className="mt-2 font-mono text-xs text-[var(--muted)]">
                  {item.compression_ratio.toFixed(2)}× · {item.psnr_db.toFixed(1)} dB · SSIM{" "}
                  {item.ssim.toFixed(3)}
                </div>
              </button>
            ))}
          </div>
          {result.rate_distortion.length > 0 ? (
            <div className="rounded-2xl border border-white/8 bg-[var(--panel)] p-4">
              <h3 className="mb-3 text-sm uppercase tracking-[0.16em] text-[var(--muted)]">
                Rate-distortion curves
              </h3>
              <RateChart curves={result.rate_distortion} />
            </div>
          ) : null}
        </>
      ) : null}
    </section>
  );
}
