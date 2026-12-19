export type PromptSample = {
  id: string;
  title: string;
  description: string;
  text: string;
};

export type TextSample = PromptSample;

export type ImageSample = {
  id: string;
  title: string;
  description: string;
};

export type PromptMetrics = {
  original_tokens: number;
  compressed_tokens: number;
  token_reduction_pct: number;
  cost_savings_usd_per_1k_requests: number;
  latency_ms: number;
  semantic_retention: number;
  jaccard_overlap: number;
  original_chars: number;
  compressed_chars: number;
};

export type PromptResult = {
  strategy: {
    id: string;
    name: string;
    summary: string;
  };
  compressed_text: string;
  metrics: PromptMetrics;
};

export type PromptCompressResponse = {
  original_text: string;
  original_tokens: number;
  target_ratio: number;
  reference_usd_per_million_tokens: number;
  results: PromptResult[];
};

export type TextCodecResult = {
  codec: string;
  original_bytes: number;
  compressed_bytes: number;
  compression_ratio: number;
  space_saving_pct: number;
  bits_per_character: number;
  encode_ms: number;
  decode_ms: number;
  encode_mib_s: number;
  decode_mib_s: number;
  round_trip_ok: boolean;
};

export type TextBenchmarkResponse = {
  original_bytes: number;
  original_chars: number;
  results: TextCodecResult[];
  winner: string | null;
};

export type ImageCodecResult = {
  codec: string;
  label: string;
  quality?: number | null;
  rank?: number;
  preview: string;
  compressed_bytes: number;
  original_bytes: number;
  reduction_pct: number;
  compression_ratio: number;
  psnr_db: number;
  ssim: number;
  bits_per_pixel: number;
};

export type RatePoint = {
  quality?: number;
  rank?: number;
  bytes: number;
  bits_per_pixel: number;
  psnr_db: number;
  ssim: number;
};

export type RateCurve = {
  codec: string;
  points: RatePoint[];
};

export type ImageCompressResponse = {
  width: number;
  height: number;
  original_bytes: number;
  original_preview: string;
  quality: number;
  rank: number;
  results: ImageCodecResult[];
  rate_distortion: RateCurve[];
};
