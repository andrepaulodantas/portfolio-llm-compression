import type { RateCurve } from "@/lib/types";

const COLORS: Record<string, string> = {
  jpeg: "#e08a4f",
  webp: "#3ec6b0",
  svd: "#e6c36a",
};

type RateChartProps = {
  curves: RateCurve[];
};

export function RateChart({ curves }: RateChartProps) {
  const width = 640;
  const height = 260;
  const pad = { l: 58, r: 18, t: 18, b: 36 };
  const points = curves.flatMap((curve) => curve.points);
  const xs = points.map((point) => Math.log10(Math.max(point.bits_per_pixel, 0.01)));
  const ys = points.map((point) => point.psnr_db);
  const minX = Math.min(...xs, 0);
  const maxX = Math.max(...xs, 1);
  const minY = Math.min(...ys, 20);
  const maxY = Math.max(...ys, 40);

  const xScale = (value: number) => {
    const logged = Math.log10(Math.max(value, 0.01));
    return pad.l + ((logged - minX) / Math.max(0.001, maxX - minX)) * (width - pad.l - pad.r);
  };
  const yScale = (value: number) =>
    height - pad.b - ((value - minY) / Math.max(0.001, maxY - minY)) * (height - pad.t - pad.b);

  return (
    <div className="overflow-x-auto">
      <svg viewBox={`0 0 ${width} ${height}`} className="h-auto w-full" preserveAspectRatio="xMidYMid meet">
        <rect x="0" y="0" width={width} height={height} fill="transparent" />
        {[0, 0.25, 0.5, 0.75, 1].map((tick) => {
          const y = pad.t + tick * (height - pad.t - pad.b);
          const value = maxY - tick * (maxY - minY);
          return (
            <g key={tick}>
              <line
                x1={pad.l}
                x2={width - pad.r}
                y1={y}
                y2={y}
                stroke="rgba(255,255,255,0.08)"
              />
              <text x={28} y={y + 4} fill="#9aa6b2" fontSize="11">
                {value.toFixed(0)}
              </text>
            </g>
          );
        })}
        <text x={width / 2} y={height - 8} fill="#9aa6b2" fontSize="11" textAnchor="middle">
          Bits per pixel (log scale)
        </text>
        <text
          x={12}
          y={height / 2}
          fill="#9aa6b2"
          fontSize="11"
          textAnchor="middle"
          transform={`rotate(-90 16 ${height / 2})`}
        >
          PSNR (dB)
        </text>
        {curves.map((curve) => {
          const color = COLORS[curve.codec] ?? "#d7dee6";
          const path = curve.points
            .map((point, index) => {
              const command = index === 0 ? "M" : "L";
              return `${command} ${xScale(point.bits_per_pixel)} ${yScale(point.psnr_db)}`;
            })
            .join(" ");
          return (
            <g key={curve.codec}>
              <path d={path} fill="none" stroke={color} strokeWidth="2.4" />
              {curve.points.map((point, index) => (
                <circle
                  key={`${curve.codec}-${index}`}
                  cx={xScale(point.bits_per_pixel)}
                  cy={yScale(point.psnr_db)}
                  r="3.5"
                  fill={color}
                />
              ))}
            </g>
          );
        })}
      </svg>
      <div className="mt-2 flex gap-4 text-xs uppercase tracking-[0.14em] text-[var(--muted)]">
        {curves.map((curve) => (
          <span key={curve.codec} className="flex items-center gap-2">
            <span
              className="inline-block h-2 w-2 rounded-full"
              style={{ background: COLORS[curve.codec] ?? "#d7dee6" }}
            />
            {curve.codec}
          </span>
        ))}
      </div>
    </div>
  );
}
