type MetricProps = {
  label: string;
  value: string;
  hint?: string;
  accent?: "copper" | "teal" | "gold" | "ice";
};

const ACCENTS: Record<NonNullable<MetricProps["accent"]>, string> = {
  copper: "text-[var(--copper)]",
  teal: "text-[var(--teal)]",
  gold: "text-[var(--gold)]",
  ice: "text-[var(--ice)]",
};

export function Metric({ label, value, hint, accent = "ice" }: MetricProps) {
  return (
    <div className="rounded-xl border border-white/8 bg-white/3 px-3 py-2">
      <div className="text-[11px] uppercase tracking-[0.16em] text-[var(--muted)]">{label}</div>
      <div className={`mt-1 font-mono text-xl ${ACCENTS[accent]}`}>{value}</div>
      {hint ? <div className="mt-1 text-xs text-[var(--muted)]">{hint}</div> : null}
    </div>
  );
}
