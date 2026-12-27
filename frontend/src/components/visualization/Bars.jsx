export default function Bars({ rows, unit, signed = false, maximum }) {
  const max = maximum ?? (unit === 'fraction' ? 1 : rows.reduce((peak, r) =>
    Number.isFinite(r.values[0]) ? Math.max(peak, Math.abs(r.values[0])) : peak, 0))
  const baseline = signed ? 50 : 0
  return <div className="training-bars">
    {rows.map(({ label, values: [value] }) => {
      const width = max && Number.isFinite(value) ? Math.abs(value) / max * (signed ? 50 : 100) : 0
      const prefix = signed && value > 0 ? '+' : ''
      return <div key={label}>
        <span>{label} · {Number.isFinite(value) ? prefix + value + ' ' + unit :
          value === 'undefined' ? 'Undefined' : 'Unavailable'}</span>
        {Number.isFinite(value) && <svg height="12" focusable="false">
          <rect width="100%" height="12" rx="4" fill="var(--sage)" />
          <rect x={(value < 0 ? baseline - width : baseline) + '%'} width={width + '%'} height="12" rx="4"
            fill={value < 0 ? 'var(--warning)' : 'var(--forest)'} />
          {signed && <line x1="50%" x2="50%" y2="12" stroke="currentColor" strokeWidth="2" />}
        </svg>}
      </div>
    })}
    <div className="round-axis">
      {signed && max > 0 && <span>−{max} {unit}</span>}
      <span>0</span>
      {(!signed || max > 0) && <span>{signed && '+'}{max} {unit}</span>}
    </div>
  </div>
}
