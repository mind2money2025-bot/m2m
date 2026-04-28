import React, { useState, useEffect } from 'react'
import { strategiesAPI } from '../services/api'

export default function Strategies() {
  const [available, setAvailable] = useState([])
  const [userStrategies, setUserStrategies] = useState([])
  const [showForm, setShowForm] = useState(false)
  const [form, setForm] = useState({ name: '', strategy_id: '', mode: 'demo', params: {} })
  const [msg, setMsg] = useState('')

  useEffect(() => { loadData() }, [])

  const loadData = async () => {
    try {
      const [avRes, usRes] = await Promise.all([
        strategiesAPI.getAvailable(),
        strategiesAPI.getUserStrategies(),
      ])
      setAvailable(avRes.data)
      setUserStrategies(usRes.data)
    } catch (err) {
      console.error(err)
    }
  }

  const addStrategy = async (e) => {
    e.preventDefault()
    try {
      await strategiesAPI.create(form)
      setMsg('Strategy added')
      setShowForm(false)
      loadData()
    } catch (err) {
      setMsg('Failed to add strategy')
    }
  }

  const toggleStrategy = async (s) => {
    try {
      await strategiesAPI.update(s.id, { is_active: !s.is_active })
      loadData()
    } catch (err) {
      console.error(err)
    }
  }

  const removeStrategy = async (id) => {
    try {
      await strategiesAPI.remove(id)
      loadData()
    } catch (err) {
      console.error(err)
    }
  }

  return (
    <div>
      <div className="page-header">
        <h1>Strategies</h1>
        <button className="btn btn-primary" onClick={() => setShowForm(!showForm)}>
          {showForm ? 'Cancel' : 'Add Strategy'}
        </button>
      </div>

      {msg && <div className="alert alert-info">{msg}</div>}

      {showForm && (
        <div className="card">
          <div className="card-header"><h2>Add Strategy</h2></div>
          <form onSubmit={addStrategy}>
            <div className="form-row">
              <div className="form-group">
                <label>Name</label>
                <input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
              </div>
              <div className="form-group">
                <label>Strategy ID</label>
                <select value={form.strategy_id} onChange={(e) => setForm({ ...form, strategy_id: e.target.value })} required>
                  <option value="">Select...</option>
                  {available.map(s => (
                    <option key={s.id} value={s.id}>{s.name} ({s.id})</option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label>Mode</label>
                <select value={form.mode} onChange={(e) => setForm({ ...form, mode: e.target.value })}>
                  <option value="demo">Demo</option>
                  <option value="live">Live</option>
                  <option value="backtest">Backtest</option>
                </select>
              </div>
            </div>
            <button type="submit" className="btn btn-primary">Save Strategy</button>
          </form>
        </div>
      )}

      {/* Available Strategies */}
      <div className="card">
        <div className="card-header">
          <h2>Available Strategies</h2>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: 16 }}>
          {available.map(s => (
            <div key={s.id} style={{ background: 'var(--bg-primary)', borderRadius: 8, padding: 16, border: '1px solid var(--border)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
                <h3 style={{ fontSize: 15 }}>{s.name}</h3>
                <span className={`badge ${s.enabled ? 'badge-success' : 'badge-warning'}`}>
                  {s.enabled ? 'Enabled' : 'Disabled'}
                </span>
              </div>
              <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                ID: {s.id} | Timeframe: {s.params?.timeframe || 'N/A'}
              </div>
              {s.params && (
                <div style={{ fontSize: 11, color: 'var(--text-secondary)', marginTop: 4 }}>
                  {Object.entries(s.params).filter(([k]) => k !== 'exchange' && k !== 'timeframe').map(([k, v]) => `${k}: ${v}`).join(' | ')}
                </div>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* User Strategies */}
      <div className="card">
        <div className="card-header">
          <h2>My Strategies</h2>
        </div>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Name</th>
                <th>Strategy</th>
                <th>Mode</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {userStrategies.length === 0 ? (
                <tr><td colSpan="5" style={{ textAlign: 'center', color: 'var(--text-secondary)' }}>No strategies configured</td></tr>
              ) : userStrategies.map(s => (
                <tr key={s.id}>
                  <td>{s.name}</td>
                  <td>{s.strategy_id}</td>
                  <td><span className="badge badge-info">{s.mode}</span></td>
                  <td>
                    <span className={`badge ${s.is_active ? 'badge-success' : 'badge-danger'}`}>
                      {s.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </td>
                  <td>
                    <button className="btn btn-outline btn-sm" onClick={() => toggleStrategy(s)} style={{ marginRight: 6 }}>
                      {s.is_active ? 'Disable' : 'Enable'}
                    </button>
                    <button className="btn btn-danger btn-sm" onClick={() => removeStrategy(s.id)}>Delete</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
