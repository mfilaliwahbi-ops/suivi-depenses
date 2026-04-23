import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import api from '../lib/api'

export default function NewExpense() {
  const navigate = useNavigate()
  const qc = useQueryClient()
  const { data: categories = [] } = useQuery({ queryKey: ['categories'], queryFn: () => api.get('/categories').then(r => r.data) })

  const [form, setForm] = useState({
    title: '', amount: '', currency: 'EUR',
    expense_date: new Date().toISOString().slice(0, 10),
    category_id: '', note: '', is_recurring: false, frequency: 'MONTHLY',
  })

  const mutation = useMutation({
    mutationFn: (data: typeof form) => api.post('/expenses', {
      ...data,
      amount: parseFloat(data.amount),
      category_id: data.category_id || null,
      frequency: data.is_recurring ? data.frequency : undefined,
    }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['dashboard'] })
      qc.invalidateQueries({ queryKey: ['expenses'] })
      navigate('/expenses')
    },
  })

  const set = (k: string, v: unknown) => setForm(f => ({ ...f, [k]: v }))

  return (
    <div>
      <div className="mb-7">
        <h1 className="font-serif text-[26px] text-ink">Nouvelle dépense</h1>
        <p className="text-[13px] text-ink-3 mt-1">Saisissez les informations de votre dépense</p>
      </div>
      <div className="max-w-[560px]">
        <div className="mb-4">
          <label className="block text-[12px] font-medium text-ink-2 uppercase tracking-[.04em] mb-1.5">Montant</label>
          <input
            className="w-full bg-cream-2 border border-border rounded-sm px-3.5 py-3.5 font-serif text-[26px] text-rose focus:outline-none focus:border-sage focus:ring-2 focus:ring-sage/10"
            placeholder="0,00 €" value={form.amount}
            onChange={e => set('amount', e.target.value)}
          />
        </div>
        <div className="grid grid-cols-2 gap-4 mb-4">
          <div>
            <label className="block text-[12px] font-medium text-ink-2 uppercase tracking-[.04em] mb-1.5">Titre</label>
            <input className="w-full bg-cream-2 border border-border rounded-sm px-3.5 py-2.5 text-sm text-ink focus:outline-none focus:border-sage" value={form.title} onChange={e => set('title', e.target.value)} />
          </div>
          <div>
            <label className="block text-[12px] font-medium text-ink-2 uppercase tracking-[.04em] mb-1.5">Date</label>
            <input type="date" className="w-full bg-cream-2 border border-border rounded-sm px-3.5 py-2.5 text-sm text-ink focus:outline-none focus:border-sage" value={form.expense_date} onChange={e => set('expense_date', e.target.value)} />
          </div>
        </div>
        <div className="mb-4">
          <label className="block text-[12px] font-medium text-ink-2 uppercase tracking-[.04em] mb-2">Catégorie</label>
          <div className="flex flex-wrap gap-2">
            {(categories as any[]).map((c: any) => (
              <button key={c.id} onClick={() => set('category_id', c.id === form.category_id ? '' : c.id)}
                className={`flex items-center gap-1.5 px-3.5 py-2 border rounded-sm text-[13px] cursor-pointer transition-all ${form.category_id === c.id ? 'border-sage bg-sage-light text-sage' : 'border-border bg-cream-2 text-ink-2 hover:border-ink-3'}`}>
                {c.icon && <span>{c.icon}</span>} {c.name}
              </button>
            ))}
          </div>
        </div>
        <div className="mb-4">
          <label className="block text-[12px] font-medium text-ink-2 uppercase tracking-[.04em] mb-1.5">Note (optionnelle)</label>
          <input className="w-full bg-cream-2 border border-border rounded-sm px-3.5 py-2.5 text-sm text-ink focus:outline-none focus:border-sage" value={form.note} onChange={e => set('note', e.target.value)} />
        </div>
        <div className="flex items-center gap-6 py-4 border-y border-border mb-6">
          <label className="flex items-center gap-2.5 cursor-pointer">
            <div onClick={() => set('is_recurring', !form.is_recurring)}
              className={`w-9 h-[22px] rounded-full relative transition-colors ${form.is_recurring ? 'bg-sage' : 'bg-cream-3'}`}>
              <div className={`absolute top-0.5 w-[18px] h-[18px] bg-white rounded-full shadow transition-all ${form.is_recurring ? 'left-[18px]' : 'left-0.5'}`} />
            </div>
            <span className="text-[13px] text-ink-2">Dépense récurrente</span>
          </label>
          {form.is_recurring && (
            <select className="bg-cream-2 border border-border rounded-sm px-3 py-1.5 text-sm text-ink" value={form.frequency} onChange={e => set('frequency', e.target.value)}>
              <option value="MONTHLY">Mensuel</option>
              <option value="ANNUAL">Annuel</option>
            </select>
          )}
        </div>
        <div className="flex gap-2.5">
          <button onClick={() => mutation.mutate(form)} disabled={!form.title || !form.amount || mutation.isPending}
            className="bg-ink text-cream text-sm font-medium px-4 py-2 rounded-sm disabled:opacity-50">
            {mutation.isPending ? 'Enregistrement…' : 'Enregistrer la dépense'}
          </button>
          <button onClick={() => navigate(-1)} className="border border-border text-ink-2 text-sm px-4 py-2 rounded-sm hover:bg-cream-2">Annuler</button>
        </div>
        {mutation.isError && <p className="text-rose text-sm mt-3">Erreur lors de l'enregistrement.</p>}
      </div>
    </div>
  )
}
