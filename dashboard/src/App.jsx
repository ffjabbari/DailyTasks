import { useEffect, useState } from 'react'
import Widget from './Widget.jsx'

// Reads the files the DailyTask runner writes (Docs/004-architecture.html): data/latest.json, data/index.json, data/runs/<day>/<trigger>.json.
// Everything from a task is shown as text and numbers, never as HTML.
const DATA = `${import.meta.env.BASE_URL}data/`
const ORDER = ['error', 'crashed', 'timeout', 'warn', 'invalid', 'ok', 'skipped']
const LABEL = { ok: 'OK', warn: 'Look at it', error: 'Error', crashed: 'Crashed', timeout: 'Timed out', invalid: 'Not run', skipped: 'Skipped' }

async function getJson(path) {
  const r = await fetch(DATA + path, { cache: 'no-cache', credentials: 'same-origin' })
  if (!r.ok) throw new Error(`${path}: ${r.status}`)
  return r.json()
}

function when(iso) {
  if (!iso) return ''
  return new Date(iso).toLocaleString('en-US', { timeZone: 'America/Chicago', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' })
}

function Tile({ t }) {
  const r = t.result
  return (
    <div className={`tile s-${t.status}`}>
      <div className="tile-head">
        <span className="badge">{LABEL[t.status] || t.status}</span>
        <h3>{t.title}</h3>
      </div>
      <p className="summary">{r ? r.summary : t.reason}</p>
      {r && <Widget kind={r.widget || 'text'} data={r.data} />}
      {r && (r.notes || []).map((n, i) => <p className="note" key={i}>{n}</p>)}
      {r && (r.links || []).filter(l => String(l.url).startsWith('https://')).map((l, i) => (
        <a className="link" key={i} href={l.url} target="_blank" rel="noopener noreferrer">{l.title}</a>
      ))}
      <div className="meta">{t.app} · {t.task}{t.seconds ? ` · ${t.seconds}s` : ''}</div>
    </div>
  )
}

export default function App() {
  const [run, setRun] = useState(null)
  const [index, setIndex] = useState(null)
  const [pick, setPick] = useState('latest')
  const [error, setError] = useState('')

  useEffect(() => { getJson('index.json').then(setIndex).catch(() => setIndex({ runs: [] })) }, [])
  useEffect(() => {
    setError('')
    const path = pick === 'latest' ? 'latest.json' : `runs/${pick}.json`
    getJson(path).then(setRun).catch(e => { setRun(null); setError(e.message.includes('403') || e.message.includes('404') ? 'No run yet.' : e.message) })
  }, [pick])

  const tasks = run ? [...run.tasks].sort((a, b) => ORDER.indexOf(a.status) - ORDER.indexOf(b.status) || a.app.localeCompare(b.app)) : []
  const badApps = run ? Object.entries(run.apps || {}).filter(([, v]) => v !== 'ok') : []

  return (
    <>
      <nav className="topnav">
        <a href="/">← FFJ Consulting</a><span className="title">Daily Tasks</span><a href="/docs2/">Private home</a>
      </nav>
      <header className="hero">
        <div className="label">Private · signed in</div>
        <h1>Daily Tasks</h1>
        {run && <p>{run.summary} · {when(run.finished || run.started)}</p>}
      </header>
      <main className="wrap">
        <div className="bar">
          <label>Run{' '}
            <select value={pick} onChange={e => setPick(e.target.value)}>
              <option value="latest">Latest</option>
              {(index?.runs || []).map(r => <option key={`${r.day}/${r.trigger}`} value={`${r.day}/${r.trigger}`}>{r.day} · {r.trigger}</option>)}
            </select>
          </label>
          {run && <span className="counts">{Object.entries(run.counts || {}).map(([k, v]) => <span key={k} className={`chip s-${k}`}>{v} {LABEL[k] || k}</span>)}</span>}
        </div>
        {error && <div className="empty">{error}</div>}
        {badApps.length > 0 && (
          <div className="problems"><b>Apps with a problem in their manifest</b>
            <ul>{badApps.map(([a, v]) => <li key={a}><b>{a}</b>: {v}</li>)}</ul>
          </div>
        )}
        <div className="grid">{tasks.map(t => <Tile key={`${t.app}/${t.task}`} t={t} />)}</div>
        <footer>DailyTasks · results are kept per each task's keep_days · standard dailytask/1</footer>
      </main>
    </>
  )
}
