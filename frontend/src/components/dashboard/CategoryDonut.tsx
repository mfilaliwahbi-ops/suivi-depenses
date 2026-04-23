import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from 'recharts'

const COLORS = ['#4a7c59', '#b07030', '#3a5f8a', '#c25c4a', '#c8c8c0']

interface Category { category_name: string; total: number; pct: number }

export default function CategoryDonut({ data }: { data: Category[] }) {
  return (
    <div>
      <ResponsiveContainer width="100%" height={130}>
        <PieChart>
          <Pie data={data} dataKey="total" nameKey="category_name" innerRadius={38} outerRadius={62} paddingAngle={2}>
            {data.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
          </Pie>
          <Tooltip formatter={(v: number) => [`${v.toLocaleString('fr-FR')} €`]} contentStyle={{ fontSize: 12, borderRadius: 6 }} />
        </PieChart>
      </ResponsiveContainer>
      <div className="flex flex-col gap-1.5 mt-2">
        {data.map((item, i) => (
          <div key={i} className="flex items-center justify-between text-xs">
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full flex-shrink-0" style={{ background: COLORS[i % COLORS.length] }} />
              <span className="text-ink-2">{item.category_name}</span>
            </div>
            <div className="flex gap-2">
              <span className="text-ink-3">{Math.round(item.pct * 100)}%</span>
              <span className="text-ink font-medium">{Number(item.total).toLocaleString('fr-FR')} €</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
