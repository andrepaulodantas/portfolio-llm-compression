type BarChartProps = {
  items: { label: string; value: number; display: string }[];
  color?: string;
};

export function BarChart({ items, color = "var(--copper)" }: BarChartProps) {
  const max = Math.max(...items.map((item) => item.value), 1);
  return (
    <div className="space-y-3">
      {items.map((item) => (
        <div key={item.label}>
          <div className="mb-1 flex items-center justify-between text-xs text-[var(--muted)]">
            <span className="uppercase tracking-[0.14em]">{item.label}</span>
            <span className="font-mono text-[var(--ice)]">{item.display}</span>
          </div>
          <div className="h-2 overflow-hidden rounded-full bg-white/8">
            <div
              className="h-full rounded-full"
              style={{ width: `${(item.value / max) * 100}%`, background: color }}
            />
          </div>
        </div>
      ))}
    </div>
  );
}
