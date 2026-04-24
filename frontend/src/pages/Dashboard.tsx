import { useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import { useDashboard } from '../hooks/useDashboard'
import StatCard from '../components/dashboard/StatCard'
import MonthlyBarChart from '../components/dashboard/MonthlyBarChart'
import CategoryDonut from '../components/dashboard/CategoryDonut'
import BudgetList from '../components/dashboard/BudgetList'
import RecentTransactions from '../components/dashboard/RecentTransactions'
import EmptyState from '../components/dashboard/EmptyState'

const MONTHS_FR = ['Janvier','Février','Mars','Avril','Mai','Juin','Juillet','Août','Septembre','Octobre','Novembre','Décembre']

function fmt(n: number) { return n.toLocaleString('fr-FR') + ' €' }

export default function Dashboard() {
  const { user } = useAuth()
  const now = new Date()
  const { data, isLoading } = useDashboard(now.getFullYear(), now.getMonth() + 1)
  const navigate = useNavigate()

  if (isLoading) return <div className="text-ink-3 text-sm">Chargement…</div>

  const hasData = data && (data.transaction_count > 0 || data.subscription_count > 0)
  const firstName = user?.full_name.split(' ')[0] ?? 'vous'

  return (
    <div>
      <div className="flex items-start justify-between mb-7">
        <div>
          <h1 className="font-serif text-[26px] text-ink tracking-tight">Bonjour, {firstName} ✦</h1>
          <p className="text-[13px] text-ink-3 mt-1">
            {MONTHS_FR[now.getMonth()]} {now.getFullYear()} · Semaine {Math.ceil(now.getDate() / 7)} sur 52
          </p>
        </div>
        <button onClick={() => navigate('/expenses/new')} className="bg-ink text-cream text-[13px] font-medium px-4 py-2 rounded-sm flex items-center gap-1.5">
          + Nouvelle dépense
        </button>
      </div>

      {!hasData ? <EmptyState /> : (
        <>
          <div className="grid grid-cols-4 gap-3.5 mb-6">
            <StatCard label="Dépenses du mois" value={fmt(Number(data.total_month))}
              change={data.total_prev_month > 0 ? `↑ +${Math.round((Number(data.total_month) / Number(data.total_prev_month) - 1) * 100)}% vs mois dernier` : undefined}
              changeType="up" highlight />
            <StatCard label="Budget restant" value={data.budget_remaining != null ? fmt(Number(data.budget_remaining)) : '—'} />
            <StatCard label="Transactions" value={String(data.transaction_count)} change="ce mois-ci" />
            <StatCard label="Abonnements actifs" value={fmt(Number(data.subscription_monthly))}
              change={`/ mois · ${data.subscription_count} actifs`} />
          </div>

          <div className="grid grid-cols-[1fr_280px] gap-4 mb-5">
            <div className="bg-cream-2 border border-border rounded-DEFAULT p-5">
              <div className="text-[12px] font-medium tracking-[.08em] uppercase text-ink-3 mb-4">Évolution mensuelle (12 mois)</div>
              <MonthlyBarChart data={data.monthly_trend} />
            </div>
            <div className="bg-cream-2 border border-border rounded-DEFAULT p-5">
              <div className="text-[12px] font-medium tracking-[.08em] uppercase text-ink-3 mb-4">Répartition par catégorie</div>
              <CategoryDonut data={data.by_category} />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="bg-cream-2 border border-border rounded-DEFAULT p-5">
              <div className="text-[12px] font-medium tracking-[.08em] uppercase text-ink-3 mb-4">Budgets du mois</div>
              {data.budget_status.length ? <BudgetList items={data.budget_status} /> : <p className="text-sm text-ink-3">Aucun budget défini.</p>}
            </div>
            <div className="bg-cream-2 border border-border rounded-DEFAULT p-5">
              <div className="text-[12px] font-medium tracking-[.08em] uppercase text-ink-3 mb-4">Dernières transactions</div>
              {data.recent_transactions.length ? <RecentTransactions items={data.recent_transactions} /> : <p className="text-sm text-ink-3">Aucune transaction.</p>}
            </div>
          </div>
        </>
      )}
    </div>
  )
}
