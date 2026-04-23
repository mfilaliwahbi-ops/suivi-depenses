import axios from 'axios'

let accessToken: string | null = null

export const setToken = (t: string | null) => { accessToken = t }
export const getToken = () => accessToken

const api = axios.create({ baseURL: '/api', withCredentials: true })

api.interceptors.request.use((config) => {
  if (accessToken) config.headers.Authorization = `Bearer ${accessToken}`
  return config
})

api.interceptors.response.use(
  (r) => r,
  async (err) => {
    if (err.response?.status === 401 && !err.config._retry) {
      err.config._retry = true
      try {
        const { data } = await axios.post('/api/auth/refresh', {}, { withCredentials: true })
        accessToken = data.access_token
        err.config.headers.Authorization = `Bearer ${accessToken}`
        return api(err.config)
      } catch {
        accessToken = null
        window.location.href = '/login'
      }
    }
    return Promise.reject(err)
  }
)

export default api
