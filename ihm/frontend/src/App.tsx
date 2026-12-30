import { useEffect, useState } from 'react'

type Slot = { slot: number; status: string; uid: string | null; name: string | null }
type Fridge = {
  id: number; name: string; online: number; battery: number | null; temp: number | null
  temp_raw: number | null; thermal: string; last_seen: number | null; fill: number; partial: boolean; slots: Slot[]
}
type Overview = { fridges: Fridge[]; fill: number | null; partial: boolean }
type Bin = { uid: string; name: string; fridge_id: number | null; slot: number | null }
type Event = { id: number; type: string; fridge_id: number; slot: number | null; name: string | null; at: number }
type Alert = { id: number; type: string; fridge_id: number; at: number; resolved_at: number | null }

const TABS = ['Tableau de bord', 'Recherche', 'Alertes', 'Historique']
const SLOT_LABEL: Record<string, string> = { empty: 'Vide', occupied: 'Occupé', anomaly: 'Anomalie', unknown: 'Inconnu' }
const THERMAL: Record<string, string> = { normal: 'normale', critical: 'SEUIL DÉPASSÉ', unavailable: 'indisponible' }
const date = (t: number) => new Date(t * 1000).toLocaleString('fr-FR')

async function api(path: string, method = 'GET', body?: object) {
  const res = await fetch('/api' + path, {
    method,
    headers: body && { 'Content-Type': 'application/json' },
    body: body && JSON.stringify(body),
  })
  if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail ?? 'Erreur serveur')
  return res.json()
}

// recharge les données toutes les 2 secondes
function usePoll<T>(path: string) {
  const [data, setData] = useState<T>()
  const [error, setError] = useState('')
  useEffect(() => {
    const load = () => api(path).then(d => { setData(d); setError('') }).catch(e => setError(e.message))
    load()
    const timer = setInterval(load, 2000)
    return () => clearInterval(timer)
  }, [path])
  return { data, error }
}

function Dashboard() {
  const { data, error } = usePoll<Overview>('/overview')
  if (!data) return <p>{error || 'Chargement…'}</p>
  const online = data.fridges.filter(f => f.online).length
  return (
    <>
      <p className="error">{error}</p>
      <p>
        Remplissage global : <b>{data.fill === null ? 'inconnu' : `${data.fill} %`}</b>
        {data.partial && ' (valeur partielle)'} · {online} en ligne, {data.fridges.length - online} hors ligne
      </p>
      <div className="grid">
        {data.fridges.map(f => (
          <section key={f.id} className={f.thermal === 'critical' ? 'card critical' : f.online ? 'card' : 'card offline'}>
            <h2>{f.name}</h2>
            <p>{f.online ? 'En ligne' : 'Hors ligne, données périmées'}</p>
            <p>Remplissage : {f.fill} %{f.partial && ' (partiel)'}</p>
            <div className="bar"><div style={{ width: `${f.fill}%` }} /></div>
            <p>Batterie : {f.battery ?? '?'} %</p>
            <p>
              Température : {f.temp === null ? 'indisponible' : `${f.temp.toFixed(1)} °C (simulée, brute ${f.temp_raw} °C)`}
              <br />État : {THERMAL[f.thermal]}
              <br />Dernière mesure : {f.last_seen ? date(f.last_seen) : 'jamais'}
            </p>
            <ul>
              {f.slots.map(s => (
                <li key={s.slot} className={s.status}>
                  Tiroir {s.slot} : {SLOT_LABEL[s.status]} {s.name}
                </li>
              ))}
            </ul>
          </section>
        ))}
      </div>
    </>
  )
}

function Search() {
  const [q, setQ] = useState('')
  const [message, setMessage] = useState('')
  const { data, error } = usePoll<Bin[]>('/bins?q=' + encodeURIComponent(q))

  const locate = (b: Bin) =>
    api(`/bins/${encodeURIComponent(b.uid)}/locate`, 'POST')
      .then(() => setMessage(`Guidage activé : frigo ${b.fridge_id}, tiroir ${b.slot}`))
      .catch(e => setMessage(e.message))

  const rename = (b: Bin) => {
    const name = window.prompt('Nouveau nom', b.name)?.trim()
    if (name) api(`/bins/${encodeURIComponent(b.uid)}`, 'PUT', { name }).catch(e => setMessage(e.message))
  }

  return (
    <>
      <input autoFocus value={q} onChange={e => setQ(e.target.value)} placeholder="Nom ou identifiant du bac" />
      <p>{message}</p>
      <p className="error">{error}</p>
      {data?.length === 0 && <p>Aucun bac trouvé : il n'est pas stocké.</p>}
      <ul>
        {data?.map(b => (
          <li key={b.uid}>
            <b>{b.name}</b> ({b.uid}) : {b.fridge_id ? `frigo ${b.fridge_id}, tiroir ${b.slot}` : "n'est plus stocké"}{' '}
            {b.fridge_id && <button onClick={() => locate(b)}>Localiser</button>}{' '}
            <button onClick={() => rename(b)}>Renommer</button>
          </li>
        ))}
      </ul>
    </>
  )
}

function Alerts() {
  const { data, error } = usePoll<Alert[]>('/alerts')
  return (
    <>
      <p className="error">{error}</p>
      {data?.length === 0 && <p>Aucune alerte.</p>}
      <ul>
        {data?.map(a => (
          <li key={a.id} className={a.resolved_at ? 'resolved' : 'anomaly'}>
            Frigo {a.fridge_id} : {a.type}, depuis {date(a.at)}
            {a.resolved_at && `, résolue ${date(a.resolved_at)}`}
          </li>
        ))}
      </ul>
    </>
  )
}

type Reading = { at: number; raw: number | null; temp: number | null; status: string }

function History() {
  const [fridge, setFridge] = useState(1)
  const events = usePoll<Event[]>('/events')
  const readings = usePoll<Reading[]>(`/fridges/${fridge}/readings`)
  return (
    <>
      <p className="error">{events.error || readings.error}</p>
      <h2>Événements</h2>
      <ul>
        {events.data?.map(e => (
          <li key={e.id}>
            {date(e.at)} : {e.type}, frigo {e.fridge_id}{e.slot && `, tiroir ${e.slot}`} {e.name}
          </li>
        ))}
      </ul>
      <h2>Températures</h2>
      <select value={fridge} onChange={e => setFridge(Number(e.target.value))}>
        {[1, 2, 3].map(n => <option key={n} value={n}>Frigo {n}</option>)}
      </select>
      <ul>
        {readings.data?.map(r => (
          <li key={r.at}>
            {date(r.at)} : {r.temp === null ? 'indisponible' : `${r.temp.toFixed(1)} °C (brute ${r.raw} °C)`}
          </li>
        ))}
      </ul>
    </>
  )
}

export default function App() {
  const [tab, setTab] = useState(TABS[0])
  const active = usePollAlerts()

  return (
    <main>
      <nav>
        {TABS.map(t => (
          <button key={t} className={t === tab ? 'selected' : ''} onClick={() => setTab(t)}>
            {t}{t === 'Alertes' && active > 0 && ` (${active})`}
          </button>
        ))}
      </nav>
      {tab === TABS[0] && <Dashboard />}
      {tab === TABS[1] && <Search />}
      {tab === TABS[2] && <Alerts />}
      {tab === TABS[3] && <History />}
    </main>
  )
}

// nombre d'alertes actives, visible depuis tous les onglets
function usePollAlerts() {
  const [count, setCount] = useState(0)
  useEffect(() => {
    const load = () =>
      api('/alerts').then((a: Alert[]) => setCount(a.filter(x => !x.resolved_at).length)).catch(() => {})
    load()
    const timer = setInterval(load, 2000)
    return () => clearInterval(timer)
  }, [])
  return count
}
