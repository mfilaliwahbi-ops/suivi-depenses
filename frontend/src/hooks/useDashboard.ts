import { useQuery } from '@tanstack/react-query'
import api from '../lib/api'

export function useDashboard(year?: number, month?: number) {
  const now = new Date()
  const y = year ?? now.getFullYear()
  const m = month ?? now.getMonth() + 1
  return useQuery({
    queryKey: ['dashboard', y, m],
    queryFn: () => api.get('/dashboard', { params: { year: y, month: m } }).then(r => r.data),
    staleTime: 60_000,
  })
}
