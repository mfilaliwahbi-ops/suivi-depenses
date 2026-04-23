import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '../lib/api'

export default function Subscriptions() {
  const qc = useQueryClient()
  const { data } = useQuery({ queryKey: ['subscriptions'], queryFn: () => api.get('/subscriptions').then(r => r.data) })

  const pause = useMutation({ mutationFn: (id: string) => api.patch(`/subscriptions/${id}/pause`), onSuccess: () => qc.invalidateQueries({ queryKey: ['subscriptions'] }) })
  const resume = useMutation({ mutationFn: (id: string) => api.patch(`/subscriptions/${id}/resume`), onSuccess: () => qc.invalidateQueries({ queryKey: ['subscriptions'] }) })

  const items: any[] = data?.items ?? []

  return (
    <div>
      <div className="flex items-start justify-between mb-7">
        <div>
          <h1 className="font-serif text-[26px] text-ink">Abonnements</h1>
          <p className="text-[13px] text-ink-3 mt-1">
            {items.filter(i=>i.is_active).length} actifs · {data ? Number(data.monthly_total).toLocaleString('fr-FR') : '…'} €/mois
          </p>
        </div>
      </div>

      {data && (
        <div className="grid grid-cols-3 gap-3 mb-6">
          <div className="bg-cream-2 border border-border rounded-DEFAULT p-5">
            <div className="text-[11px] font-medium uppercase tracking-[.08em] text-ink-3 mb-2.5">Coût mensuel</div>
            <div className="font-serif text-[26px] text-ink">{Number(data.monthly_total).toLocaleString('fr-FR')} €</div>
          </div>
          <div className="bg-cream-2 border border-border rounded-DEFAULT p-5">
            <div className="text-[11px] font-medium uppercase tracking-[.08em] text-ink-3 mb-2.5">Coût annuel estimé</div>
            <div className="font-serif text-[26px] text-ink">{Number(data.annual_total).toLocaleString('fr-FR')} €</div>
          </div>
          <div className="bg-cream-2 border border-border rounded-DEFAULT p-5">
            <div className="text-[11px] font-medium uppercase tracking-[.08em] text-ink-3 mb-2.5">Prochain prélèvement</div>
            <div className="font-serif text-[26px] text-ink">{data.next_charge_amount ? `${Number(data.next_charge_amount).toLocaleString('fr-FR')} €` : '—'}</div>
            {data.next_charge_days != null && <div className="text-xs text-ink-3 mt-1">dans {data.next_charge_days} jours</div>}
          </div>
        </div>
      )}

      <div className="flex flex-col gap-2.5">
        {items.map((s: any) => (
          <div key={s.id} className={`flex items-center gap-4 bg-cream-2 border border-border rounded-DEFAULT px-4 py-3.5 transition-opacity ${!s.is_active ? 'opacity-55' : ''}`}>
            <div className="w-10 h-10 rounded-[10px] bg-sage-light flex items-center justify-center text-lg flex-shrink-0">⚙</div>
            <div className="flex-1">
              <div className="text-sm font-medium text-ink">{s.title}</div>
              <div className="text-xs text-ink-3 mt-0.5 flex items-center gap-1">
                <span className={`w-1.5 h-1.5 rounded-full inline-block ${s.is_active ? 'bg-sage' : 'bg-ink-4'}`} />
                {s.is_active ? 'Actif' : 'Suspendu'} · {s.frequency === 'MONTHLY' ? 'Mensuel' : 'Annuel'}
                {s.is_active && ` · Prochain : ${new Date(s.next_run_at).toLocaleDateString('fr-FR', { day: 'numeric', month: 'short', year: 'numeric' })}`}
              </div>
            </div>
            <div className="text-right mr-4">
              <div className="font-serif text-[17px] text-ink">{Number(s.amount).toLocaleString('fr-FR')} €</div>
              <div className="text-xs text-ink-3">/ {s.frequency === 'MONTHLY' ? 'mois' : 'an'}</div>
            </div>
            <div className="flex gap-1.5">
              {s.is_active
                ? <button onClick={() => pause.mutate(s.id)} className="w-[30px] h-[30px] border border-border rounded-sm text-ink-3 hover:text-amber flex items-center justify-center text-xs">⏸</button>
                : <button onClick={() => resume.mutate(s.id)} className="w-[30px] h-[30px] border border-border rounded-sm text-ink-3 hover:text-sage flex items-center justify-center text-xs">▶</button>
              }
            </div>
          </div>
        ))}
        {items.length === 0 && <p className="text-sm text-ink-3 py-8 text-center">Aucun abonnement enregistré.</p>}
      </div>
    </div>
  )
}
