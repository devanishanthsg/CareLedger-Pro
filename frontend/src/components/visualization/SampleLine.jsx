export default function SampleLine({ rows, unit, coordinate = 'round', cadence = 1, domain, ceiling,
  label = value => 'Round ' + value }) {
  const start = domain?.[0] ?? rows[0][coordinate]
  const end = domain?.[1] ?? rows.at(-1)[coordinate]
  const values = rows.map(r => r.values[0]).filter(Number.isFinite)
  const low = values.reduce((a, b) => Math.min(a, b), 0)
  const high = ceiling ?? (unit === 'fraction' ? 1 : values.reduce((a, b) => Math.max(a, b), 0) || 1)
  const x = r => start === end ? 200 : 400 * ((r[coordinate] - start) / (end - start))
  const scale = Math.max(high, -low)
  const y = r => 150 * ((high / scale - r.values[0] / scale) / (high / scale - low / scale))
  const valid = r => Number.isFinite(r?.values[0])
  return <div className="round-chart">
    <div>{high} {unit}</div>
    <svg viewBox="0 0 400 150" focusable="false">
      {[0, 75, 150].map(y => <line key={y} x2="400" y1={y} y2={y} stroke="var(--sage)" />)}
      {rows.map((row, i) => {
        const prev = rows[i - 1]
        return valid(row) && <g key={row[coordinate]}>
          {valid(prev) && cadence != null && row[coordinate] - prev[coordinate] === cadence &&
            <line x1={x(prev)} x2={x(row)} y1={y(prev)} y2={y(row)} stroke="var(--teal)" strokeWidth="3" />}
          {row.peak && <circle cx={x(row)} cy={y(row)} r="10" fill="none" stroke="var(--forest)" strokeWidth="2" />}
          <circle cx={x(row)} cy={y(row)} r="5" fill="var(--forest)" />
        </g>
      })}
    </svg>
    <div>{low} {unit}</div>
    <div className="round-axis">{start === end ? <span>{label(start)}</span> :
      <><span>{label(start)}</span><span>{label(end)}</span></>}</div>
  </div>
}
