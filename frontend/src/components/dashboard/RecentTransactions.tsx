interface Expense {
  id: string; title: string; amount: number; expense_date: string
  category?: { name: string; color_hex?: string }
}

const TAG_COLORS: Record<string, string> = {
  Transport: 'bg-blue-light text-blue',
  Repas: 'bg-amber-light text-amber',
  Logiciels: 'bg-sage-light text-sage',
  Bureau: 'bg-cream-3 text-ink-2',
}

export default function RecentTransactions({ items }: { items: Expense[] }) {
  return (
    <div className="divide-y divide-border">
      {items.map(e => {
        const catName = e.category?.name ?? 'Autre'
        const tagClass = TAG_COLORS[catName] ?? 'bg-rose-light text-rose'
        return (
          <div key={e.id} className="flex items-center gap-3.5 py-3">
            <div className="w-9 h-9 rounded-lg bg-cream-3 flex items-center justify-center text-sm flex-shrink-0">💳</div>
            <div className="flex-1">
              <div className="text-[13.5px] font-medium text-ink">{e.title}</div>
              <div className="text-[11.5px] text-ink-3 mt-0.5">
                {new Date(e.expense_date).toLocaleDateString('fr-FR', { day: 'numeric', month: 'short' })}
                {' · '}
                <span className={`text-[10.5px] font-medium px-2 py-0.5 rounded-full ${tagClass}`}>{catName}</span>
              </div>
            </div>
            <div className="text-sm font-medium text-rose">−{Number(e.amount).toLocaleString('fr-FR')} €</div>
          </div>
        )
      })}
    </div>
  )
}
