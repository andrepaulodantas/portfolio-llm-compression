"use client";

import { useEffect, useState } from "react";
import { ImageLab } from "@/components/ImageLab";
import { Metric } from "@/components/Metric";
import { PromptLab } from "@/components/PromptLab";
import { TextBenchmark } from "@/components/TextBenchmark";
import { getJson, postForm, postJson } from "@/lib/api";
import type {
  ImageCompressResponse,
  ImageSample,
  PromptCompressResponse,
  PromptSample,
  TextBenchmarkResponse,
  TextSample,
} from "@/lib/types";

type TabId = "prompt" | "text" | "image";

const TABS: { id: TabId; label: string }[] = [
  { id: "prompt", label: "Prompt Lab" },
  { id: "text", label: "Text Benchmark" },
  { id: "image", label: "Image Lab" },
];

export function Studio() {
  const [tab, setTab] = useState<TabId>("prompt");
  const [error, setError] = useState<string | null>(null);

  const [promptSamples, setPromptSamples] = useState<PromptSample[]>([]);
  const [promptSample, setPromptSample] = useState("rag-context");
  const [promptText, setPromptText] = useState("");
  const [targetRatio, setTargetRatio] = useState(0.55);
  const [promptLoading, setPromptLoading] = useState(false);
  const [promptResult, setPromptResult] = useState<PromptCompressResponse | null>(null);

  const [textSamples, setTextSamples] = useState<TextSample[]>([]);
  const [textSample, setTextSample] = useState("json-events");
  const [benchText, setBenchText] = useState("");
  const [textLoading, setTextLoading] = useState(false);
  const [textResult, setTextResult] = useState<TextBenchmarkResponse | null>(null);

  const [imageSamples, setImageSamples] = useState<ImageSample[]>([]);
  const [imageSample, setImageSample] = useState("spectrum");
  const [quality, setQuality] = useState(60);
  const [rank, setRank] = useState(24);
  const [imageLoading, setImageLoading] = useState(false);
  const [imageResult, setImageResult] = useState<ImageCompressResponse | null>(null);
  const [selectedCodec, setSelectedCodec] = useState("jpeg");
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);

  async function runPrompt(text = promptText, ratio = targetRatio) {
    setPromptLoading(true);
    setError(null);
    try {
      const payload = await postJson<PromptCompressResponse>("/api/compress/prompt", {
        text,
        target_ratio: ratio,
      });
      setPromptResult(payload);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Prompt compression failed");
    } finally {
      setPromptLoading(false);
    }
  }

  async function runText(text = benchText) {
    setTextLoading(true);
    setError(null);
    try {
      const payload = await postJson<TextBenchmarkResponse>("/api/benchmark/text", {
        text,
        repeats: 4,
      });
      setTextResult(payload);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Text benchmark failed");
    } finally {
      setTextLoading(false);
    }
  }

  async function runImage(sampleId = imageSample, nextQuality = quality, nextRank = rank) {
    setImageLoading(true);
    setError(null);
    try {
      const payload = await postJson<ImageCompressResponse>("/api/compress/image", {
        sample_id: sampleId,
        quality: nextQuality,
        rank: nextRank,
        include_curves: true,
      });
      setImageResult(payload);
      setUploadedFile(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Image compression failed");
    } finally {
      setImageLoading(false);
    }
  }

  async function runUpload(file: File) {
    setImageLoading(true);
    setError(null);
    try {
      const form = new FormData();
      form.append("file", file);
      form.append("quality", String(quality));
      form.append("rank", String(rank));
      form.append("include_curves", "true");
      const payload = await postForm<ImageCompressResponse>("/api/compress/image/upload", form);
      setImageResult(payload);
      setUploadedFile(file);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Image upload failed");
    } finally {
      setImageLoading(false);
    }
  }

  useEffect(() => {
    let cancelled = false;
    async function bootstrap() {
      try {
        const [prompts, texts, images] = await Promise.all([
          getJson<{ samples: PromptSample[] }>("/api/samples/prompts"),
          getJson<{ samples: TextSample[] }>("/api/samples/texts"),
          getJson<{ samples: ImageSample[] }>("/api/samples/images"),
        ]);
        if (cancelled) return;
        setPromptSamples(prompts.samples);
        setTextSamples(texts.samples);
        setImageSamples(images.samples);
        const defaultPrompt = prompts.samples.find((sample) => sample.id === "rag-context") ?? prompts.samples[0];
        const defaultText = texts.samples.find((sample) => sample.id === "json-events") ?? texts.samples[0];
        if (defaultPrompt) {
          setPromptText(defaultPrompt.text);
          await runPrompt(defaultPrompt.text, 0.55);
        }
        if (defaultText) {
          setBenchText(defaultText.text);
          await runText(defaultText.text);
        }
        await runImage("spectrum", 60, 24);
      } catch (err) {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : "Could not reach the TokenPress API");
        }
      }
    }
    void bootstrap();
    return () => {
      cancelled = true;
    };
    // Bootstrap once on mount so the dashboard opens with live results.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div className="mx-auto flex w-full max-w-[1440px] flex-1 flex-col px-6 py-4">
      <header className="mb-4 flex flex-wrap items-center justify-between gap-4 border-b border-white/8 pb-4">
        <div>
          <div className="flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-[var(--copper)] font-semibold text-[#1a110b]">
              TP
            </div>
            <div>
              <h1 className="text-3xl font-semibold tracking-tight">TokenPress</h1>
              <p className="text-sm text-[var(--muted)]">
                LLM token, text, and image compression studio · André Paulo Dantas de Araújo
              </p>
            </div>
          </div>
        </div>
        <div className="rounded-full border border-white/10 px-4 py-2 text-xs uppercase tracking-[0.18em] text-[var(--muted)]">
          CPU-only · no API keys
        </div>
      </header>

      <nav className="mb-4 flex flex-wrap gap-2">
        {TABS.map((item) => (
          <button
            key={item.id}
            type="button"
            onClick={() => setTab(item.id)}
            className={`rounded-full px-4 py-2 text-sm ${
              tab === item.id ? "bg-white text-[#12171d]" : "border border-white/10 text-[var(--muted)]"
            }`}
          >
            {item.label}
          </button>
        ))}
      </nav>

      {error ? (
        <div className="mb-4 rounded-xl border border-red-400/30 bg-red-500/10 px-4 py-3 text-sm text-red-100">
          {error}
        </div>
      ) : null}

      <section className="mb-4 grid gap-3 md:grid-cols-4">
        <Metric
          label="Prompt tokens"
          value={promptResult ? String(promptResult.original_tokens) : "—"}
          hint="BPE-style estimate"
        />
        <Metric
          label="Best token cut"
          value={
            promptResult
              ? `${Math.max(...promptResult.results.map((item) => item.metrics.token_reduction_pct)).toFixed(1)}%`
              : "—"
          }
          accent="copper"
        />
        <Metric
          label="Lossless winner"
          value={textResult?.winner?.toUpperCase() ?? "—"}
          hint={
            textResult
              ? `${Math.max(...textResult.results.map((item) => item.compression_ratio)).toFixed(2)}× ratio`
              : "zlib / gzip / bz2 / lzma"
          }
          accent="teal"
        />
        <Metric
          label="Image SSIM"
          value={
            imageResult
              ? (
                  imageResult.results.find((item) => item.codec === selectedCodec) ?? imageResult.results[0]
                ).ssim.toFixed(3)
              : "—"
          }
          hint="JPEG preview vs original"
          accent="gold"
        />
      </section>

      {tab === "prompt" ? (
        <PromptLab
          samples={promptSamples}
          selectedSample={promptSample}
          text={promptText}
          targetRatio={targetRatio}
          loading={promptLoading}
          result={promptResult}
          onSample={(id) => {
            const sample = promptSamples.find((item) => item.id === id);
            setPromptSample(id);
            if (sample) {
              setPromptText(sample.text);
              void runPrompt(sample.text, targetRatio);
            }
          }}
          onText={setPromptText}
          onRatio={setTargetRatio}
          onRun={() => void runPrompt()}
        />
      ) : null}

      {tab === "text" ? (
        <TextBenchmark
          samples={textSamples}
          selectedSample={textSample}
          text={benchText}
          loading={textLoading}
          result={textResult}
          onSample={(id) => {
            const sample = textSamples.find((item) => item.id === id);
            setTextSample(id);
            if (sample) {
              setBenchText(sample.text);
              void runText(sample.text);
            }
          }}
          onText={setBenchText}
          onRun={() => void runText()}
        />
      ) : null}

      {tab === "image" ? (
        <ImageLab
          samples={imageSamples}
          selectedSample={uploadedFile ? "" : imageSample}
          quality={quality}
          rank={rank}
          loading={imageLoading}
          result={imageResult}
          selectedCodec={selectedCodec}
          onSample={(id) => {
            setImageSample(id);
            void runImage(id, quality, rank);
          }}
          onQuality={setQuality}
          onRank={setRank}
          onCodec={setSelectedCodec}
          onRun={() => {
            if (uploadedFile) {
              void runUpload(uploadedFile);
            } else {
              void runImage();
            }
          }}
          onUpload={(file) => void runUpload(file)}
        />
      ) : null}

      <footer className="mt-10 border-t border-white/8 pt-4 text-xs text-[var(--muted)]">
        TokenPress estimates tokens with an offline BPE-style tokenizer and reports TF-IDF cosine
        retention. Image metrics use real codec bitstreams plus truncated SVD reconstruction.
      </footer>
    </div>
  );
}
