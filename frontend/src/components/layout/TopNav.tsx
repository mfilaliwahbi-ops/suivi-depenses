import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../../contexts/AuthContext'

const navItems = [
  { to: '/', label: 'Tableau de bord' },
  { to: '/expenses', label: 'Dépenses' },
  { to: '/categories', label: 'Catégories' },
  { to: '/subscriptions', label: 'Abonnements' },
]

export default function TopNav() {
  const { user, logout } = useAuth()
  const initials = user?.full_name.split(' ').map(n => n[0]).join('').slice(0, 2).toUpperCase() ?? '?'

  return (
    <nav className="bg-ink flex items-center justify-between px-7 h-[52px] flex-shrink-0">
      <span className="font-serif text-[18px] text-cream tracking-tight">SpendTrack</span>
      <div className="flex gap-1">
        {navItems.map(({ to, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) =>
              `text-[13px] px-3.5 py-1.5 rounded-sm transition-all ${
                isActive ? 'text-cream bg-white/10' : 'text-ink-3 hover:text-cream hover:bg-white/8'
              }`
            }
          >
            {label}
          </NavLink>
        ))}
      </div>
      <div className="flex items-center gap-2.5">
        <button className="w-[30px] h-[30px] rounded-full bg-white/8 text-ink-3 text-sm flex items-center justify-center">🔔</button>
        <button
          onClick={logout}
          className="w-[30px] h-[30px] rounded-full bg-sage flex items-center justify-center text-white text-xs font-medium"
          title={user?.full_name}
        >
          {initials}
        </button>
      </div>
    </nav>
  )
}
