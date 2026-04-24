interface BudgetStatus {
  category_name: string; budget_amount: number; spent_amount: number; pct: number; status: string
}

export default function BudgetList({ items }: { items: BudgetStatus[] }) {
  const fillColor = (s: string) => s === 'over' ? 'bg-rose' : s === 'warn' ? 'bg-amber' : 'bg-sage'
  return (
    <div className="flex flex-col gap-3.5">
      {items.map((b, i) => (
        <div key={i}>
          <div className="flex justify-between items-baseline mb-1.5">
            <span className="text-[13px] font-medium text-ink-2">{b.category_name}</span>
            <span className="text-xs text-ink-3">
              {Number(b.spent_amount).toLocaleString('fr-FR')} € / {Number(b.budget_amount).toLocaleString('fr-FR')} €
            </span>
          </div>
          <div className="h-1.5 bg-cream-3 rounded-full overflow-hidden">
            <div className={`h-full rounded-full ${fillColor(b.status)}`} style={{ width: `${Math.min(b.pct * 100, 100)}%` }} />
          </div>
        </div>
      ))}
    </div>
  )
}
