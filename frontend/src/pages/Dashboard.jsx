import React, { useState, useEffect } from 'react'
import { tradingAPI, watchlistAPI } from '../services/api'
import TradingViewChart from '../components/TradingViewChart'

export default function Dashboard() {
  const [account, setAccount] = useState(null)
  const [positions, setPositions] = useState([])
  const [recentTrades, setRecentTrades] = useState([])
  const [watchlists, setWatchlists] = useState([])
  const [selectedSymbol, setSelectedSymbol] = useState('RELIANCE')

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      const [accRes, posRes, tradeRes, wlRes] = await Promise.all([
        tradingAPI.getDemoAccount(),
        tradingAPI.getPositions(),
        tradingAPI.getTrades(),
        watchlistAPI.list(),
      ])
      setAccount(accRes.data)
      setPositions(posRes.data)
      setRecentTrades(tradeRes.data.slice(0, 5))
      setWatchlists(wlRes.data)
    } catch (err) {
      console.error('Dashboard load error:', err)
    }
  }

  return (
    <div>
      <div className="page-header">
        <h1>Dashboard</h1>
        <span style={{ color: 'var(--text-secondary)', fontSize: 13 }}>v0.0.1</span>
      </div>

      {/* Stats */}
      <div className="stats-grid">
        <div className="stat-card">
          <div className="label">Demo Balance</div>
          <div className="value">
            {account ? `₹${account.balance.toLocaleString()}` : '---'}
          </div>
        </div>
        <div className="stat-card">
          <div className="label">Total P&L</div>
          <div className={`value ${account?.pnl >= 0 ? 'positive' : 'negative'}`}>
            {account ? `₹${account.pnl.toLocaleString()}` : '---'}
          </div>
        </div>
        <div className="stat-card">
          <div className="label">Return %</div>
          <div className={`value ${account?.pnl_pct >= 0 ? 'positive' : 'negative'}`}>
            {account ? `${account.pnl_pct}%` : '---'}
          </div>
        </div>
        <div className="stat-card">
          <div className="label">Open Positions</div>
          <div className="value">{positions.length}</div>
        </div>
      </div>

      {/* Chart */}
      <div className="card">
        <div className="card-header">
          <h2>Market Chart</h2>
          <select
            value={selectedSymbol}
            onChange={(e) => setSelectedSymbol(e.target.value)}
            style={{ width: 'auto' }}
          >
            {['RELIANCE', 'TCS', 'HDFCBANK', 'INFY', 'ICICIBANK', 'SBIN', 'ITC'].map(s => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        </div>
        <TradingViewChart symbol={selectedSymbol} />
      </div>

      {/* Open Positions & Recent Trades */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20 }}>
        <div className="card">
          <div className="card-header">
            <h2>Open Positions</h2>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Symbol</th>
                  <th>Side</th>
                  <th>Qty</th>
                  <th>Avg Price</th>
                  <th>P&L</th>
                </tr>
              </thead>
              <tbody>
                {positions.length === 0 ? (
                  <tr><td colSpan="5" style={{ textAlign: 'center', color: 'var(--text-secondary)' }}>No open positions</td></tr>
                ) : positions.map(p => (
                  <tr key={p.id}>
                    <td>{p.symbol}</td>
                    <td><span className={`badge ${p.side === 'BUY' ? 'badge-success' : 'badge-danger'}`}>{p.side}</span></td>
                    <td>{p.quantity}</td>
                    <td>₹{p.avg_price.toFixed(2)}</td>
                    <td style={{ color: p.pnl >= 0 ? 'var(--success)' : 'var(--danger)' }}>₹{p.pnl.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h2>Recent Trades</h2>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Symbol</th>
                  <th>Side</th>
                  <th>Qty</th>
                  <th>Price</th>
                  <th>P&L</th>
                </tr>
              </thead>
              <tbody>
                {recentTrades.length === 0 ? (
                  <tr><td colSpan="5" style={{ textAlign: 'center', color: 'var(--text-secondary)' }}>No trades yet</td></tr>
                ) : recentTrades.map(t => (
                  <tr key={t.id}>
                    <td>{t.symbol}</td>
                    <td><span className={`badge ${t.side === 'BUY' ? 'badge-success' : 'badge-danger'}`}>{t.side}</span></td>
                    <td>{t.quantity}</td>
                    <td>₹{t.price.toFixed(2)}</td>
                    <td style={{ color: t.pnl >= 0 ? 'var(--success)' : 'var(--danger)' }}>₹{t.pnl.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* Watchlists */}
      {watchlists.length > 0 && (
        <div className="card" style={{ marginTop: 20 }}>
          <div className="card-header">
            <h2>Watchlists</h2>
          </div>
          <div style={{ display: 'flex', gap: 16, flexWrap: 'wrap' }}>
            {watchlists.map((wl, idx) => (
              <div key={idx} style={{ flex: '1 1 250px' }}>
                <h3 style={{ fontSize: 14, color: 'var(--accent)', marginBottom: 8 }}>{wl.name}</h3>
                <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
                  {wl.symbols.map(s => (
                    <button
                      key={s}
                      className="badge badge-info"
                      onClick={() => setSelectedSymbol(s)}
                      style={{ cursor: 'pointer', border: 'none' }}
                    >
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
