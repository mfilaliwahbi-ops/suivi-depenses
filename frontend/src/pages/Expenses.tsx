import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '../lib/api'

const TAG: Record<string, string> = {
  Transport: 'bg-blue-light text-blue', Repas: 'bg-amber-light text-amber',
  Logiciels: 'bg-sage-light text-sage', Bureau: 'bg-cream-3 text-ink-2',
}

export default function Expenses() {
  const navigate = useNavigate()
  const qc = useQueryClient()
  const now = new Date()
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [year, setYear] = useState(now.getFullYear())
  const [month, setMonth] = useState(now.getMonth() + 1)

  const { data } = useQuery({
    queryKey: ['expenses', page, search, year, month],
    queryFn: () => api.get('/expenses', { params: { page, per_page: 7, search: search || undefined, period_year: year, period_month: month } }).then(r => r.data),
  })

  const del = useMutation({
    mutationFn: (id: string) => api.delete(`/expenses/${id}`),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['expenses'] }); qc.invalidateQueries({ queryKey: ['dashboard'] }) },
  })

  const items: any[] = data?.items ?? []

  return (
    <div>
      <div className="flex items-start justify-between mb-7">
        <div>
          <h1 className="font-serif text-[26px] text-ink">Mes dépenses</h1>
          <p className="text-[13px] text-ink-3 mt-1">{data?.total ?? '…'} transactions</p>
        </div>
        <div className="flex gap-2">
          <button onClick={() => api.post('/exports', { format: 'xlsx', period_year: year, period_month: month }).then(r => { const url = URL.createObjectURL(new Blob([r.data])); const a = document.createElement('a'); a.href = url; a.download = `depenses-${year}-${month}.xlsx`; a.click() })}
            className="border border-border text-ink-2 text-[13px] px-4 py-2 rounded-sm hover:bg-cream-2 flex items-center gap-1.5">↓ Exporter</button>
          <button onClick={() => navigate('/expenses/new')} className="bg-ink text-cream text-[13px] font-medium px-4 py-2 rounded-sm">+ Nouvelle dépense</button>
        </div>
      </div>

      <div className="flex items-center gap-2.5 mb-5 flex-wrap">
        <input className="bg-cream-2 border border-border rounded-sm px-3.5 py-2 text-[13px] text-ink focus:outline-none focus:border-sage flex-1 min-w-[160px]"
          placeholder="Rechercher une dépense…" value={search} onChange={e => { setSearch(e.target.value); setPage(1) }} />
        <select className="bg-cream-2 border border-border rounded-full px-3.5 py-1.5 text-xs text-ink-2" value={month} onChange={e => setMonth(+e.target.value)}>
          {Array.from({length:12},(_,i)=>i+1).map(m=><option key={m} value={m}>{new Date(2000,m-1).toLocaleString('fr-FR',{month:'long'})}</option>)}
        </select>
        <select className="bg-cream-2 border border-border rounded-full px-3.5 py-1.5 text-xs text-ink-2" value={year} onChange={e => setYear(+e.target.value)}>
          {[2024,2025,2026].map(y=><option key={y}>{y}</option>)}
        </select>
      </div>

      <div className="bg-cream-2 border border-border rounded-DEFAULT overflow-hidden mb-3.5">
        <table className="w-full text-[13px] border-collapse">
          <thead>
            <tr>
              {['Date','Titre','Catégorie','Collaborateur','Montant',''].map(h=>(
                <th key={h} className="text-left text-[10.5px] font-medium uppercase tracking-[.08em] text-ink-3 px-3 py-3 border-b border-border first:pl-5 last:pr-5">{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {items.length === 0 && (
              <tr><td colSpan={6} className="text-center text-ink-3 py-10 text-sm">Aucune dépense pour cette période.</td></tr>
            )}
            {items.map((e: any) => {
              const catName = e.category?.name ?? '—'
              const tag = TAG[catName] ?? 'bg-rose-light text-rose'
              return (
                <tr key={e.id} className="hover:bg-cream-3/30">
                  <td className="pl-5 pr-3 py-3 text-ink-3">{new Date(e.expense_date).toLocaleDateString('fr-FR',{day:'numeric',month:'short'})}</td>
                  <td className="px-3 py-3 font-medium text-ink">{e.title}</td>
                  <td className="px-3 py-3"><span className={`text-[10.5px] font-medium px-2 py-0.5 rounded-full ${tag}`}>{catName}</span></td>
                  <td className="px-3 py-3 text-ink-3">{e.user?.full_name ?? '—'}</td>
                  <td className="px-3 py-3 font-medium text-rose text-right pr-5">−{Number(e.amount).toLocaleString('fr-FR')} €</td>
                  <td className="pr-5">
                    <button onClick={() => { if(confirm('Supprimer ?')) del.mutate(e.id) }} className="text-ink-3 hover:text-rose text-lg">⋯</button>
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>

      {data && data.pages > 1 && (
        <div className="flex justify-between items-center">
          <div className="text-xs text-ink-3">Affichage {(page-1)*7+1}–{Math.min(page*7, data.total)} sur {data.total}</div>
          <div className="flex gap-1.5">
            <button disabled={page<=1} onClick={()=>setPage(p=>p-1)} className="border border-border text-ink-2 text-xs px-3 py-1.5 rounded-sm disabled:opacity-40">← Précédent</button>
            <button disabled={page>=data.pages} onClick={()=>setPage(p=>p+1)} className="border border-border text-ink-2 text-xs px-3 py-1.5 rounded-sm disabled:opacity-40">Suivant →</button>
          </div>
        </div>
      )}
    </div>
  )
}
