import React from 'react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'

export default function Layout() {
  const navigate = useNavigate()
  const user = JSON.parse(localStorage.getItem('m2m_user') || '{}')

  const logout = () => {
    localStorage.removeItem('m2m_token')
    localStorage.removeItem('m2m_user')
    navigate('/login')
  }

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="sidebar-logo">
          <h1>M2M</h1>
          <small>Trading Platform v0.0.1</small>
        </div>
        <nav className="sidebar-nav">
          <NavLink to="/" end>Dashboard</NavLink>
          <NavLink to="/trading">Trading</NavLink>
          <NavLink to="/backtest">Backtest</NavLink>
          <NavLink to="/strategies">Strategies</NavLink>
          <NavLink to="/brokers">Brokers</NavLink>
          {user.is_admin && <NavLink to="/admin">Admin Panel</NavLink>}
        </nav>
        <div style={{ position: 'absolute', bottom: 20, left: 0, right: 0, padding: '0 20px' }}>
          <div style={{ color: 'var(--text-secondary)', fontSize: 12, marginBottom: 8 }}>
            {user.username || 'User'}
          </div>
          <button className="btn btn-outline btn-sm" onClick={logout} style={{ width: '100%', justifyContent: 'center' }}>
            Logout
          </button>
        </div>
      </aside>
      <main className="main-content">
        <Outlet />
      </main>
    </div>
  )
}
