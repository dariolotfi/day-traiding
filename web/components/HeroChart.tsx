export default function HeroChart() {
  const candles = [
    { x: 10, open: 120, close: 100, high: 128, low: 96 },
    { x: 34, open: 100, close: 112, high: 116, low: 94 },
    { x: 58, open: 112, close: 90, high: 118, low: 86 },
    { x: 82, open: 90, close: 70, high: 94, low: 64 },
    { x: 106, open: 70, close: 82, high: 90, low: 62 },
    { x: 130, open: 82, close: 58, high: 86, low: 52 },
    { x: 154, open: 58, close: 66, high: 70, low: 48 },
    { x: 178, open: 66, close: 40, high: 70, low: 34 },
    { x: 202, open: 40, close: 48, high: 54, low: 30 },
    { x: 226, open: 48, close: 20, high: 52, low: 14 },
    { x: 250, open: 20, close: 30, high: 36, low: 12 },
    { x: 274, open: 30, close: 8, high: 34, low: 4 },
  ];

  return (
    <div className="relative overflow-hidden rounded-2xl border border-white/10 bg-gradient-to-b from-white/[0.04] to-transparent p-4">
      <svg viewBox="0 0 300 170" className="h-full w-full" role="img" aria-label="Illustrative candlestick chart">
        <defs>
          <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#22c55e" stopOpacity="0.25" />
            <stop offset="100%" stopColor="#22c55e" stopOpacity="0" />
          </linearGradient>
        </defs>

        {[1, 2, 3, 4].map((i) => (
          <line key={i} x1="0" y1={i * 34} x2="300" y2={i * 34} stroke="rgba(148,163,184,0.12)" strokeWidth="1" />
        ))}

        <path
          d="M10,140 L34,128 L58,110 L82,96 L106,88 L130,64 L154,58 L178,32 L202,40 L226,14 L250,24 L274,4"
          fill="none"
          stroke="#38bdf8"
          strokeWidth="1.5"
          strokeDasharray="4 3"
          opacity="0.6"
        />

        {candles.map((c, i) => {
          const bullish = c.close < c.open;
          const color = bullish ? "#22c55e" : "#f43f5e";
          const bodyTop = Math.min(c.open, c.close);
          const bodyBottom = Math.max(c.open, c.close);
          return (
            <g key={i}>
              <line x1={c.x} y1={c.high} x2={c.x} y2={c.low} stroke={color} strokeWidth="1.5" />
              <rect
                x={c.x - 6}
                y={bodyTop}
                width="12"
                height={Math.max(bodyBottom - bodyTop, 2)}
                fill={color}
                rx="1.5"
              />
            </g>
          );
        })}

        <g transform="translate(202, -6)">
          <path d="M0 20 L-8 32 L8 32 Z" fill="#22c55e" />
        </g>
        <text x="150" y="10" textAnchor="middle" fontSize="8" fill="#94a3b8" fontFamily="ui-monospace, monospace">
          long setup: trend + momentum + volatility aligned
        </text>
      </svg>
      <span className="absolute bottom-3 right-4 text-[10px] uppercase tracking-wide text-slate-500">
        illustrative, not live data
      </span>
    </div>
  );
}
