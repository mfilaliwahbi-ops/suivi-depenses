import { NavLink } from 'react-router-dom'

const sections = [
  {
    title: 'Général',
    items: [
      { to: '/', label: 'Tableau de bord', icon: '◻' },
      { to: '/expenses', label: 'Mes dépenses', icon: '◻' },
    ],
  },
  {
    title: 'Équipe',
    items: [
      { to: '/subscriptions', label: 'Abonnements', icon: '◻' },
    ],
  },
  {
    title: 'Compte',
    items: [
      { to: '/categories', label: 'Catégories', icon: '◻' },
    ],
  },
]

export default function Sidebar() {
  return (
    <aside className="bg-cream-2 border-r border-border w-[220px] flex-shrink-0 p-4 flex flex-col gap-1">
      {sections.map(({ title, items }) => (
        <div key={title}>
          <div className="text-[10px] font-medium tracking-[.1em] uppercase text-ink-4 px-2.5 pt-3 pb-1.5">{title}</div>
          {items.map(({ to, label, icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                `flex items-center gap-2.5 px-3 py-2 rounded-sm text-[13.5px] transition-all ${
                  isActive ? 'bg-ink text-cream' : 'text-ink-2 hover:bg-cream-3 hover:text-ink'
                }`
              }
            >
              <span className="text-sm opacity-70">{icon}</span>
              {label}
            </NavLink>
          ))}
        </div>
      ))}
    </aside>
  )
}
