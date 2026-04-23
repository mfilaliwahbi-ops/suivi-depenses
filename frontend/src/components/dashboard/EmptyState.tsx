import { useNavigate } from 'react-router-dom'

export default function EmptyState() {
  const navigate = useNavigate()
  return (
    <div className="flex flex-col items-center justify-center py-16 text-center">
      <div className="w-[120px] h-[120px] rounded-full bg-cream-2 border-2 border-dashed border-cream-3 flex items-center justify-center text-5xl mb-6">✦</div>
      <h2 className="font-serif text-[22px] text-ink mb-2.5">Bienvenue dans SpendTrack</h2>
      <p className="text-sm text-ink-3 max-w-sm leading-relaxed font-light mb-8">
        Vos dépenses et analyses apparaîtront ici. Commencez par créer vos catégories, puis enregistrez votre première dépense.
      </p>
      <div className="flex gap-3 mb-8">
        {['Créez vos catégories', 'Définissez vos budgets', 'Enregistrez une dépense'].map((s, i) => (
          <div key={i} className="flex flex-col items-center gap-2 text-xs text-ink-3 max-w-[110px]">
            <div className="w-7 h-7 rounded-full bg-cream-3 text-ink-2 font-medium text-sm flex items-center justify-center">{i + 1}</div>
            <div>{s}</div>
          </div>
        ))}
      </div>
      <div className="flex gap-2.5">
        <button onClick={() => navigate('/categories')} className="bg-ink text-cream text-sm font-medium px-4 py-2 rounded-sm">+ Créer mes catégories</button>
        <button onClick={() => navigate('/expenses/new')} className="border border-border text-ink-2 text-sm px-4 py-2 rounded-sm hover:bg-cream-2">Ajouter une dépense</button>
      </div>
    </div>
  )
}
