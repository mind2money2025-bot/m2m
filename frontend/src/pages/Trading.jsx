import React, { useState, useEffect } from 'react'
import { tradingAPI } from '../services/api'
import TradingViewChart from '../components/TradingViewChart'

export default function Trading() {
  const [mode, setMode] = useState('demo')
  const [account, setAccount] = useState(null)
  const [orders, setOrders] = useState([])
  const [positions, setPositions] = useState([])
  const [form, setForm] = useState({
    symbol: 'RELIANCE',
    exchange: 'NSE',
    side: 'BUY',
    quantity: 10,
    order_type: 'MARKET',
    price: 0,
    broker: 'demo',
    mode: 'demo',
  })
  const [msg, setMsg] = useState('')
  const [error, setError] = useState('')

  useEffect(() => { loadData() }, [mode])

  const loadData = async () => {
    try {
      const [accRes, ordRes, posRes] = await Promise.all([
        tradingAPI.getDemoAccount(),
        tradingAPI.getOrders(mode),
        tradingAPI.getPositions(mode),
      ])
      setAccount(accRes.data)
      setOrders(ordRes.data)
      setPositions(posRes.data)
    } catch (err) {
      console.error(err)
    }
  }

  const placeOrder = async (e) => {
    e.preventDefault()
    setMsg('')
    setError('')
    try {
      const res = await tradingAPI.placeOrder({ ...form, mode })
      setMsg(res.data.message)
      loadData()
    } catch (err) {
      setError(err.response?.data?.detail || 'Order failed')
    }
  }

  const closePosition = async (pos) => {
    try {
      await tradingAPI.closePosition({ position_id: pos.id })
      setMsg(`Closed position: ${pos.symbol}`)
      loadData()
    } catch (err) {
      setError('Failed to close position')
    }
  }

  const resetDemo = async () => {
    try {
      await tradingAPI.resetDemo()
      setMsg('Demo account reset')
      loadData()
    } catch (err) {
      setError('Failed to reset')
    }
  }

  return (
    <div>
      <div className="page-header">
        <h1>Trading</h1>
        <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
          <div className="tabs" style={{ marginBottom: 0, borderBottom: 'none' }}>
            <button className={`tab ${mode === 'demo' ? 'active' : ''}`} onClick={() => setMode('demo')}>Demo</button>
            <button className={`tab ${mode === 'live' ? 'active' : ''}`} onClick={() => setMode('live')}>Live</button>
          </div>
          {mode === 'demo' && (
            <button className="btn btn-outline btn-sm" onClick={resetDemo}>Reset Demo</button>
          )}
        </div>
      </div>

      {msg && <div className="alert alert-success">{msg}</div>}
      {error && <div className="alert alert-danger">{error}</div>}

      {/* Account Stats */}
      {account && mode === 'demo' && (
        <div className="stats-grid">
          <div className="stat-card">
            <div className="label">Balance</div>
            <div className="value">₹{account.balance.toLocaleString()}</div>
          </div>
          <div className="stat-card">
            <div className="label">P&L</div>
            <div className={`value ${account.pnl >= 0 ? 'positive' : 'negative'}`}>
              ₹{account.pnl.toLocaleString()}
            </div>
          </div>
        </div>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 350px', gap: 20 }}>
        {/* Chart */}
        <div className="card">
          <TradingViewChart symbol={form.symbol} />
        </div>

        {/* Order Form */}
        <div className="card">
          <div className="card-header">
            <h2>Place Order</h2>
          </div>
          <form onSubmit={placeOrder}>
            <div className="form-group">
              <label>Symbol</label>
              <input value={form.symbol} onChange={(e) => setForm({ ...form, symbol: e.target.value.toUpperCase() })} />
            </div>
            <div className="form-group">
              <label>Exchange</label>
              <select value={form.exchange} onChange={(e) => setForm({ ...form, exchange: e.target.value })}>
                <option value="NSE">NSE</option>
                <option value="BSE">BSE</option>
                <option value="NFO">NFO</option>
              </select>
            </div>
            <div className="form-group">
              <label>Side</label>
              <div style={{ display: 'flex', gap: 8 }}>
                <button type="button" className={`btn btn-sm ${form.side === 'BUY' ? 'btn-success' : 'btn-outline'}`}
                  onClick={() => setForm({ ...form, side: 'BUY' })} style={{ flex: 1 }}>BUY</button>
                <button type="button" className={`btn btn-sm ${form.side === 'SELL' ? 'btn-danger' : 'btn-outline'}`}
                  onClick={() => setForm({ ...form, side: 'SELL' })} style={{ flex: 1 }}>SELL</button>
              </div>
            </div>
            <div className="form-group">
              <label>Quantity</label>
              <input type="number" value={form.quantity} onChange={(e) => setForm({ ...form, quantity: parseInt(e.target.value) || 0 })} min="1" />
            </div>
            <div className="form-group">
              <label>Order Type</label>
              <select value={form.order_type} onChange={(e) => setForm({ ...form, order_type: e.target.value })}>
                <option value="MARKET">Market</option>
                <option value="LIMIT">Limit</option>
              </select>
            </div>
            {form.order_type === 'LIMIT' && (
              <div className="form-group">
                <label>Price</label>
                <input type="number" step="0.05" value={form.price} onChange={(e) => setForm({ ...form, price: parseFloat(e.target.value) || 0 })} />
              </div>
            )}
            <button type="submit" className={`btn ${form.side === 'BUY' ? 'btn-success' : 'btn-danger'}`} style={{ width: '100%', justifyContent: 'center' }}>
              {form.side} {form.symbol}
            </button>
          </form>
        </div>
      </div>

      {/* Positions */}
      <div className="card" style={{ marginTop: 20 }}>
        <div className="card-header">
          <h2>Open Positions</h2>
        </div>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Symbol</th>
                <th>Exchange</th>
                <th>Side</th>
                <th>Qty</th>
                <th>Avg Price</th>
                <th>P&L</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {positions.length === 0 ? (
                <tr><td colSpan="7" style={{ textAlign: 'center', color: 'var(--text-secondary)' }}>No open positions</td></tr>
              ) : positions.map(p => (
                <tr key={p.id}>
                  <td>{p.symbol}</td>
                  <td>{p.exchange}</td>
                  <td><span className={`badge ${p.side === 'BUY' ? 'badge-success' : 'badge-danger'}`}>{p.side}</span></td>
                  <td>{p.quantity}</td>
                  <td>₹{p.avg_price.toFixed(2)}</td>
                  <td style={{ color: p.pnl >= 0 ? 'var(--success)' : 'var(--danger)' }}>₹{p.pnl.toFixed(2)}</td>
                  <td>
                    <button className="btn btn-outline btn-sm" onClick={() => closePosition(p)}>Close</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Orders */}
      <div className="card" style={{ marginTop: 20 }}>
        <div className="card-header">
          <h2>Order History</h2>
        </div>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Symbol</th>
                <th>Side</th>
                <th>Type</th>
                <th>Qty</th>
                <th>Price</th>
                <th>Status</th>
                <th>Time</th>
              </tr>
            </thead>
            <tbody>
              {orders.length === 0 ? (
                <tr><td colSpan="7" style={{ textAlign: 'center', color: 'var(--text-secondary)' }}>No orders yet</td></tr>
              ) : orders.map(o => (
                <tr key={o.id}>
                  <td>{o.symbol}</td>
                  <td><span className={`badge ${o.side === 'BUY' ? 'badge-success' : 'badge-danger'}`}>{o.side}</span></td>
                  <td>{o.order_type}</td>
                  <td>{o.quantity}</td>
                  <td>₹{o.price.toFixed(2)}</td>
                  <td><span className={`badge ${o.status === 'EXECUTED' ? 'badge-success' : o.status === 'PENDING' ? 'badge-warning' : 'badge-danger'}`}>{o.status}</span></td>
                  <td style={{ fontSize: 11, color: 'var(--text-secondary)' }}>{new Date(o.created_at).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
