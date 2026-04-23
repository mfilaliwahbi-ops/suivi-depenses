import { createContext, useContext, useEffect, useState, ReactNode } from 'react'
import api, { setToken } from '../lib/api'

interface User { id: string; email: string; full_name: string; role: string; org_id: string }
interface AuthCtx { user: User | null; loading: boolean; logout: () => Promise<void> }

const Ctx = createContext<AuthCtx>({ user: null, loading: true, logout: async () => {} })

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const params = new URLSearchParams(window.location.search)
    const t = params.get('token')
    if (t) {
      setToken(t)
      window.history.replaceState({}, '', window.location.pathname)
    }
    api.get('/auth/me')
      .then(({ data }) => setUser(data))
      .catch(() => setUser(null))
      .finally(() => setLoading(false))
  }, [])

  const logout = async () => {
    await api.post('/auth/logout')
    setToken(null)
    setUser(null)
    window.location.href = '/login'
  }

  return <Ctx.Provider value={{ user, loading, logout }}>{children}</Ctx.Provider>
}

export const useAuth = () => useContext(Ctx)
