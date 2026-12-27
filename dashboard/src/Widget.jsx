// The four widget types of dailytask/1 (Docs/002-standard.html). Values are rendered as text only.

function fmt(v) {
  if (v === null || v === undefined) return '—'
  if (typeof v === 'number') return Number.isInteger(v) ? v.toLocaleString('en-US') : v.toLocaleString('en-US', { maximumFractionDigits: 2 })
  return String(v)
}

function NumberWidget({ data }) {
  return <div className="w-number"><span className="value">{fmt(data?.value)}</span> <span className="unit">{data?.unit || ''}</span><div className="lbl">{data?.label || ''}</div></div>
}

function TableWidget({ data }) {
  const cols = Array.isArray(data?.columns) ? data.columns : []
  const rows = Array.isArray(data?.rows) ? data.rows.slice(0, 200) : []
  return (
    <div className="w-table"><table>
      <thead><tr>{cols.map((c, i) => <th key={i}>{fmt(c)}</th>)}</tr></thead>
      <tbody>{rows.map((r, i) => <tr key={i}>{(Array.isArray(r) ? r : [r]).map((c, j) => <td key={j}>{fmt(c)}</td>)}</tr>)}</tbody>
    </table></div>
  )
}

function TextWidget({ data }) {
  return <pre className="w-text">{String(data?.text ?? '').slice(0, 4000)}</pre>
}

function ChartWidget({ data }) {
  const series = Array.isArray(data?.series) ? data.series : []
  const ys = series.flatMap(s => (Array.isArray(s.y) ? s.y : [])).filter(v => typeof v === 'number')
  if (!ys.length) return null
  const max = Math.max(...ys), min = Math.min(0, ...ys), n = Math.max(...series.map(s => s.y.length))
  const W = 300, H = 90, x = i => (n <= 1 ? 0 : (i / (n - 1)) * W), y = v => H - ((v - min) / (max - min || 1)) * H
  const colors = ['#0c2340', '#e8a020', '#0073cf']
  return (
    <svg className="w-chart" viewBox={`-4 -4 ${W + 8} ${H + 8}`} role="img" aria-label="chart">
      {series.map((s, k) => <polyline key={k} fill="none" stroke={colors[k % 3]} strokeWidth="2" points={s.y.map((v, i) => `${x(i)},${y(v)}`).join(' ')} />)}
    </svg>
  )
}

export default function Widget({ kind, data }) {
  if (kind === 'number') return <NumberWidget data={data} />
  if (kind === 'table') return <TableWidget data={data} />
  if (kind === 'chart') return <ChartWidget data={data} />
  return data?.text ? <TextWidget data={data} /> : null
}
