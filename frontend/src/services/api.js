import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  headers: { 'Content-Type': 'application/json' },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('m2m_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('m2m_token')
      localStorage.removeItem('m2m_user')
      window.location.href = '/login'
    }
    return Promise.reject(err)
  }
)

export default api

// Auth
export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  verifyOTP: (data) => api.post('/auth/verify-otp', data),
  resendOTP: (data) => api.post('/auth/resend-otp', data),
}

// Trading
export const tradingAPI = {
  getDemoAccount: () => api.get('/trading/demo/account'),
  resetDemo: () => api.post('/trading/demo/reset'),
  placeOrder: (data) => api.post('/trading/orders', data),
  getOrders: (mode = 'demo') => api.get(`/trading/orders?mode=${mode}`),
  getPositions: (mode = 'demo') => api.get(`/trading/positions?mode=${mode}`),
  closePosition: (data) => api.post('/trading/positions/close', data),
  getTrades: (mode = 'demo') => api.get(`/trading/trades?mode=${mode}`),
}

// Backtest
export const backtestAPI = {
  run: (data) => api.post('/backtest/run', data),
  getResults: () => api.get('/backtest/results'),
  getDetail: (id) => api.get(`/backtest/results/${id}`),
}

// Strategies
export const strategiesAPI = {
  getAvailable: () => api.get('/strategies/available'),
  getUserStrategies: () => api.get('/strategies/'),
  create: (data) => api.post('/strategies/', data),
  update: (id, data) => api.put(`/strategies/${id}`, data),
  remove: (id) => api.delete(`/strategies/${id}`),
}

// Brokers
export const brokersAPI = {
  list: () => api.get('/brokers/'),
  connect: (data) => api.post('/brokers/connect', data),
  disconnect: (name) => api.post(`/brokers/disconnect/${name}`),
}

// Watchlist
export const watchlistAPI = {
  list: () => api.get('/watchlist/'),
}

// Admin
export const adminAPI = {
  dashboard: () => api.get('/admin/dashboard'),
  listUsers: () => api.get('/admin/users'),
  updateUser: (id, data) => api.put(`/admin/users/${id}`, data),
  deleteUser: (id) => api.delete(`/admin/users/${id}`),
  listOrders: () => api.get('/admin/orders'),
  listTrades: () => api.get('/admin/trades'),
  listPositions: () => api.get('/admin/positions'),
}
