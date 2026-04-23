import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '../lib/api'

interface Category { id: string; name: string; icon?: string; color_hex?: string; is_archived: boolean }

export default function Categories() {
  const qc = useQueryClient()
  const { data: cats = [] } = useQuery<Category[]>({ queryKey: ['categories'], queryFn: () => api.get('/categories').then(r => r.data) })

  const [modal, setModal] = useState<{ open: boolean; cat?: Category }>({ open: false })
  const [form, setForm] = useState({ name: '', icon: '', color_hex: '#4a7c59' })

  const create = useMutation({
    mutationFn: (d: typeof form) => api.post('/categories', d),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['categories'] }); setModal({ open: false }) },
  })
  const update = useMutation({
    mutationFn: ({ id, d }: { id: string; d: typeof form }) => api.put(`/categories/${id}`, d),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['categories'] }); setModal({ open: false }) },
  })
  const remove = useMutation({
    mutationFn: (id: string) => api.delete(`/categories/${id}`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['categories'] }),
  })

  const openNew = () => { setForm({ name: '', icon: '', color_hex: '#4a7c59' }); setModal({ open: true }) }
  const openEdit = (c: Category) => { setForm({ name: c.name, icon: c.icon ?? '', color_hex: c.color_hex ?? '#4a7c59' }); setModal({ open: true, cat: c }) }
  const save = () => modal.cat ? update.mutate({ id: modal.cat.id, d: form }) : create.mutate(form)

  return (
    <div>
      <div className="flex items-start justify-between mb-7">
        <div>
          <h1 className="font-serif text-[26px] text-ink">Catégories</h1>
          <p className="text-[13px] text-ink-3 mt-1">{cats.length} catégories actives · Gérez vos budgets par catégorie</p>
        </div>
        <button onClick={openNew} className="bg-ink text-cream text-[13px] font-medium px-4 py-2 rounded-sm">+ Nouvelle catégorie</button>
      </div>

      <div className="flex flex-col gap-2.5">
        {cats.map(c => (
          <div key={c.id} className="flex items-center gap-4 bg-cream-2 border border-border rounded-DEFAULT px-4 py-3.5">
            <div className="w-9 h-9 rounded-lg flex items-center justify-center text-lg flex-shrink-0" style={{ background: c.color_hex + '22' }}>
              {c.icon ?? '📂'}
            </div>
            <div className="flex-1">
              <div className="text-sm font-medium text-ink">{c.name}</div>
              {c.is_archived && <span className="text-[10.5px] text-ink-3 bg-cream-3 px-2 py-0.5 rounded-full">Archivée</span>}
            </div>
            <div className="flex gap-1.5">
              <button onClick={() => openEdit(c)} className="w-[30px] h-[30px] rounded-sm border border-border text-ink-3 hover:text-ink flex items-center justify-center text-xs">✏</button>
              <button onClick={() => { if(confirm(`Supprimer « ${c.name} » ?`)) remove.mutate(c.id) }}
                className="w-[30px] h-[30px] rounded-sm border border-border text-ink-3 hover:text-rose flex items-center justify-center text-xs">✕</button>
            </div>
          </div>
        ))}
        {cats.length === 0 && <p className="text-sm text-ink-3 py-8 text-center">Aucune catégorie. Créez-en une pour commencer.</p>}
      </div>

      {modal.open && (
        <div className="fixed inset-0 bg-ink/40 flex items-center justify-center z-50" onClick={e => e.target === e.currentTarget && setModal({ open: false })}>
          <div className="bg-cream rounded-lg border border-border p-6 w-[400px]">
            <h2 className="font-serif text-xl text-ink mb-5">{modal.cat ? 'Modifier' : 'Nouvelle catégorie'}</h2>
            <div className="mb-3">
              <label className="block text-[12px] font-medium text-ink-2 uppercase tracking-[.04em] mb-1.5">Nom</label>
              <input className="w-full bg-cream-2 border border-border rounded-sm px-3.5 py-2.5 text-sm focus:outline-none focus:border-sage" value={form.name} onChange={e => setForm(f => ({ ...f, name: e.target.value }))} />
            </div>
            <div className="grid grid-cols-2 gap-3 mb-5">
              <div>
                <label className="block text-[12px] font-medium text-ink-2 uppercase tracking-[.04em] mb-1.5">Icône (emoji)</label>
                <input className="w-full bg-cream-2 border border-border rounded-sm px-3.5 py-2.5 text-sm focus:outline-none focus:border-sage" value={form.icon} onChange={e => setForm(f => ({ ...f, icon: e.target.value }))} placeholder="✈" />
              </div>
              <div>
                <label className="block text-[12px] font-medium text-ink-2 uppercase tracking-[.04em] mb-1.5">Couleur</label>
                <input type="color" className="w-full h-10 bg-cream-2 border border-border rounded-sm cursor-pointer" value={form.color_hex} onChange={e => setForm(f => ({ ...f, color_hex: e.target.value }))} />
              </div>
            </div>
            <div className="flex gap-2.5">
              <button onClick={save} disabled={!form.name || create.isPending || update.isPending} className="bg-ink text-cream text-sm font-medium px-4 py-2 rounded-sm disabled:opacity-50">
                {create.isPending || update.isPending ? 'Enregistrement…' : 'Enregistrer'}
              </button>
              <button onClick={() => setModal({ open: false })} className="border border-border text-ink-2 text-sm px-4 py-2 rounded-sm hover:bg-cream-2">Annuler</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
