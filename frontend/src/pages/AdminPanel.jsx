import React, { useState, useEffect } from 'react'
import { adminAPI } from '../services/api'

export default function AdminPanel() {
  const [tab, setTab] = useState('dashboard')
  const [dashboard, setDashboard] = useState(null)
  const [users, setUsers] = useState([])
  const [orders, setOrders] = useState([])
  const [trades, setTrades] = useState([])
  const [positions, setPositions] = useState([])
  const [msg, setMsg] = useState('')
  const [error, setError] = useState('')

  useEffect(() => { loadTab() }, [tab])

  const loadTab = async () => {
    try {
      switch (tab) {
        case 'dashboard': {
          const res = await adminAPI.dashboard()
          setDashboard(res.data)
          break
        }
        case 'users': {
          const res = await adminAPI.listUsers()
          setUsers(res.data)
          break
        }
        case 'orders': {
          const res = await adminAPI.listOrders()
          setOrders(res.data)
          break
        }
        case 'trades': {
          const res = await adminAPI.listTrades()
          setTrades(res.data)
          break
        }
        case 'positions': {
          const res = await adminAPI.listPositions()
          setPositions(res.data)
          break
        }
      }
    } catch (err) {
      if (err.response?.status === 403) {
        setError('Admin access required')
      }
    }
  }

  const toggleUser = async (userId, field, value) => {
    try {
      await adminAPI.updateUser(userId, { [field]: value })
      setMsg('User updated')
      loadTab()
    } catch (err) {
      setError('Update failed')
    }
  }

  const deactivateUser = async (userId) => {
    try {
      await adminAPI.deleteUser(userId)
      setMsg('User deactivated')
      loadTab()
    } catch (err) {
      setError('Failed to deactivate')
    }
  }

  return (
    <div>
      <div className="page-header">
        <h1>Admin Panel</h1>
      </div>

      {error && <div className="alert alert-danger">{error}</div>}
      {msg && <div className="alert alert-success">{msg}</div>}

      <div className="tabs">
        {['dashboard', 'users', 'orders', 'trades', 'positions'].map(t => (
          <button key={t} className={`tab ${tab === t ? 'active' : ''}`} onClick={() => setTab(t)}>
            {t.charAt(0).toUpperCase() + t.slice(1)}
          </button>
        ))}
      </div>

      {/* Dashboard */}
      {tab === 'dashboard' && dashboard && (
        <div className="stats-grid">
          {Object.entries(dashboard).map(([key, value]) => (
            <div key={key} className="stat-card">
              <div className="label">{key.replace(/_/g, ' ')}</div>
              <div className="value">{value}</div>
            </div>
          ))}
        </div>
      )}

      {/* Users */}
      {tab === 'users' && (
        <div className="card">
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Username</th>
                  <th>Email</th>
                  <th>Name</th>
                  <th>Active</th>
                  <th>Admin</th>
                  <th>Verified</th>
                  <th>Created</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {users.map(u => (
                  <tr key={u.id}>
                    <td>{u.id}</td>
                    <td>{u.username}</td>
                    <td>{u.email}</td>
                    <td>{u.full_name}</td>
                    <td><span className={`badge ${u.is_active ? 'badge-success' : 'badge-danger'}`}>{u.is_active ? 'Yes' : 'No'}</span></td>
                    <td><span className={`badge ${u.is_admin ? 'badge-warning' : 'badge-info'}`}>{u.is_admin ? 'Yes' : 'No'}</span></td>
                    <td><span className={`badge ${u.is_verified ? 'badge-success' : 'badge-danger'}`}>{u.is_verified ? 'Yes' : 'No'}</span></td>
                    <td style={{ fontSize: 11 }}>{new Date(u.created_at).toLocaleDateString()}</td>
                    <td>
                      <button className="btn btn-outline btn-sm" onClick={() => toggleUser(u.id, 'is_active', !u.is_active)} style={{ marginRight: 4 }}>
                        {u.is_active ? 'Deactivate' : 'Activate'}
                      </button>
                      <button className="btn btn-outline btn-sm" onClick={() => toggleUser(u.id, 'is_admin', !u.is_admin)}>
                        {u.is_admin ? 'Remove Admin' : 'Make Admin'}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Orders */}
      {tab === 'orders' && (
        <div className="card">
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>User</th>
                  <th>Symbol</th>
                  <th>Side</th>
                  <th>Qty</th>
                  <th>Price</th>
                  <th>Status</th>
                  <th>Mode</th>
                  <th>Time</th>
                </tr>
              </thead>
              <tbody>
                {orders.length === 0 ? (
                  <tr><td colSpan="9" style={{ textAlign: 'center', color: 'var(--text-secondary)' }}>No orders</td></tr>
                ) : orders.map(o => (
                  <tr key={o.id}>
                    <td>{o.id}</td>
                    <td>{o.user_id}</td>
                    <td>{o.symbol}</td>
                    <td><span className={`badge ${o.side === 'BUY' ? 'badge-success' : 'badge-danger'}`}>{o.side}</span></td>
                    <td>{o.quantity}</td>
                    <td>₹{o.price?.toFixed(2)}</td>
                    <td><span className={`badge ${o.status === 'EXECUTED' ? 'badge-success' : 'badge-warning'}`}>{o.status}</span></td>
                    <td>{o.mode}</td>
                    <td style={{ fontSize: 11 }}>{new Date(o.created_at).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Trades */}
      {tab === 'trades' && (
        <div className="card">
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>User</th>
                  <th>Symbol</th>
                  <th>Side</th>
                  <th>Qty</th>
                  <th>Price</th>
                  <th>P&L</th>
                  <th>Mode</th>
                  <th>Time</th>
                </tr>
              </thead>
              <tbody>
                {trades.length === 0 ? (
                  <tr><td colSpan="9" style={{ textAlign: 'center', color: 'var(--text-secondary)' }}>No trades</td></tr>
                ) : trades.map(t => (
                  <tr key={t.id}>
                    <td>{t.id}</td>
                    <td>{t.user_id}</td>
                    <td>{t.symbol}</td>
                    <td><span className={`badge ${t.side === 'BUY' ? 'badge-success' : 'badge-danger'}`}>{t.side}</span></td>
                    <td>{t.quantity}</td>
                    <td>₹{t.price?.toFixed(2)}</td>
                    <td style={{ color: t.pnl >= 0 ? 'var(--success)' : 'var(--danger)' }}>₹{t.pnl?.toFixed(2)}</td>
                    <td>{t.mode}</td>
                    <td style={{ fontSize: 11 }}>{new Date(t.created_at).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Positions */}
      {tab === 'positions' && (
        <div className="card">
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>User</th>
                  <th>Symbol</th>
                  <th>Side</th>
                  <th>Qty</th>
                  <th>Avg Price</th>
                  <th>Current</th>
                  <th>P&L</th>
                  <th>Mode</th>
                </tr>
              </thead>
              <tbody>
                {positions.length === 0 ? (
                  <tr><td colSpan="9" style={{ textAlign: 'center', color: 'var(--text-secondary)' }}>No open positions</td></tr>
                ) : positions.map(p => (
                  <tr key={p.id}>
                    <td>{p.id}</td>
                    <td>{p.user_id}</td>
                    <td>{p.symbol}</td>
                    <td><span className={`badge ${p.side === 'BUY' ? 'badge-success' : 'badge-danger'}`}>{p.side}</span></td>
                    <td>{p.quantity}</td>
                    <td>₹{p.avg_price?.toFixed(2)}</td>
                    <td>₹{p.current_price?.toFixed(2)}</td>
                    <td style={{ color: p.pnl >= 0 ? 'var(--success)' : 'var(--danger)' }}>₹{p.pnl?.toFixed(2)}</td>
                    <td>{p.mode}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}
