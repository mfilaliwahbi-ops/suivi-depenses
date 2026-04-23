interface Props {
  label: string
  value: string
  change?: string
  changeType?: 'up' | 'down' | 'neutral'
  highlight?: boolean
}

export default function StatCard({ label, value, change, changeType = 'neutral', highlight }: Props) {
  const changeColor = changeType === 'up' ? 'text-rose' : changeType === 'down' ? 'text-sage' : 'text-ink-3'
  return (
    <div className={`rounded-DEFAULT border p-5 ${highlight ? 'bg-sage-light border-sage-mid' : 'bg-cream-2 border-border'}`}>
      <div className="text-[11px] font-medium tracking-[.08em] uppercase text-ink-3 mb-2.5">{label}</div>
      <div className={`font-serif text-[26px] leading-none tracking-tight ${highlight ? 'text-sage' : 'text-ink'}`}>{value}</div>
      {change && <div className={`text-xs mt-1.5 flex items-center gap-1 ${changeColor}`}>{change}</div>}
    </div>
  )
}
