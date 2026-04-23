import { BarChart, Bar, XAxis, ResponsiveContainer, Tooltip } from 'recharts'

const MONTHS_FR = ['Jan','Fév','Mar','Avr','Mai','Jun','Jul','Aoû','Sep','Oct','Nov','Déc']

interface Point { year: number; month: number; total: number }

export default function MonthlyBarChart({ data }: { data: Point[] }) {
  const formatted = data.map(p => ({ name: MONTHS_FR[p.month - 1], total: Number(p.total) }))
  return (
    <ResponsiveContainer width="100%" height={130}>
      <BarChart data={formatted} barCategoryGap="30%">
        <XAxis dataKey="name" tick={{ fontSize: 10, fill: '#8a8a82' }} axisLine={false} tickLine={false} />
        <Tooltip
          cursor={{ fill: 'rgba(0,0,0,0.04)' }}
          formatter={(v: number) => [`${v.toLocaleString('fr-FR')} €`, 'Total']}
          contentStyle={{ fontSize: 12, borderRadius: 6, border: '1px solid #dddad2' }}
        />
        <Bar dataKey="total" fill="#1a1a18" radius={[3, 3, 0, 0]} />
      </BarChart>
    </ResponsiveContainer>
  )
}
