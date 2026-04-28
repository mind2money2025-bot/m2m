import React, { useState, useEffect } from 'react'
import { backtestAPI, strategiesAPI } from '../services/api'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

export default function Backtest() {
  const [strategies, setStrategies] = useState([])
  const [results, setResults] = useState([])
  const [selectedResult, setSelectedResult] = useState(null)
  const [form, setForm] = useState({
    strategy_id: 'sma_crossover',
    symbol: 'RELIANCE',
    exchange: 'NSE',
    start_date: '2024-01-01',
    end_date: '2024-12-31',
    initial_capital: 1000000,
    params: {},
  })
  const [loading, setLoading] = useState(false)
  const [msg, setMsg] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      const [stratRes, resultRes] = await Promise.all([
        strategiesAPI.getAvailable(),
        backtestAPI.getResults(),
      ])
      setStrategies(stratRes.data)
      setResults(resultRes.data)
    } catch (err) {
      console.error(err)
    }
  }

  const runBacktest = async (e) => {
    e.preventDefault()
    setLoading(true)
    setMsg('')
    setError('')
    try {
      const res = await backtestAPI.run(form)
      setMsg(`Backtest completed: ${res.data.total_return_pct}% return`)
      setSelectedResult(res.data)
      loadData()
    } catch (err) {
      setError(err.response?.data?.detail || 'Backtest failed')
    } finally {
      setLoading(false)
    }
  }

  const viewDetail = async (id) => {
    try {
      const res = await backtestAPI.getDetail(id)
      setSelectedResult(res.data)
    } catch (err) {
      console.error(err)
    }
  }

  return (
    <div>
      <div className="page-header">
        <h1>Backtesting</h1>
      </div>

      {msg && <div className="alert alert-success">{msg}</div>}
      {error && <div className="alert alert-danger">{error}</div>}

      <div style={{ display: 'grid', gridTemplateColumns: '350px 1fr', gap: 20 }}>
        {/* Backtest Form */}
        <div className="card">
          <div className="card-header">
            <h2>Run Backtest</h2>
          </div>
          <form onSubmit={runBacktest}>
            <div className="form-group">
              <label>Strategy</label>
              <select value={form.strategy_id} onChange={(e) => setForm({ ...form, strategy_id: e.target.value })}>
                {strategies.map(s => (
                  <option key={s.id} value={s.id}>{s.name}</option>
                ))}
                {strategies.length === 0 && (
                  <>
                    <option value="sma_crossover">SMA Crossover</option>
                    <option value="rsi_reversal">RSI Reversal</option>
                  </>
                )}
              </select>
            </div>
            <div className="form-group">
              <label>Symbol</label>
              <input value={form.symbol} onChange={(e) => setForm({ ...form, symbol: e.target.value.toUpperCase() })} />
            </div>
            <div className="form-group">
              <label>Start Date</label>
              <input type="date" value={form.start_date} onChange={(e) => setForm({ ...form, start_date: e.target.value })} />
            </div>
            <div className="form-group">
              <label>End Date</label>
              <input type="date" value={form.end_date} onChange={(e) => setForm({ ...form, end_date: e.target.value })} />
            </div>
            <div className="form-group">
              <label>Initial Capital (₹)</label>
              <input type="number" value={form.initial_capital} onChange={(e) => setForm({ ...form, initial_capital: parseInt(e.target.value) || 0 })} />
            </div>
            <button type="submit" className="btn btn-primary" style={{ width: '100%', justifyContent: 'center' }} disabled={loading}>
              {loading ? 'Running...' : 'Run Backtest'}
            </button>
          </form>
        </div>

        {/* Results */}
        <div>
          {selectedResult && (
            <div className="card">
              <div className="card-header">
                <h2>Backtest Result: {selectedResult.symbol}</h2>
                <span className="badge badge-info">{selectedResult.strategy_id}</span>
              </div>
              <div className="stats-grid">
                <div className="stat-card">
                  <div className="label">Total Return</div>
                  <div className={`value ${selectedResult.total_return_pct >= 0 ? 'positive' : 'negative'}`}>
                    {selectedResult.total_return_pct}%
                  </div>
                </div>
                <div className="stat-card">
                  <div className="label">Final Capital</div>
                  <div className="value">₹{selectedResult.final_capital?.toLocaleString()}</div>
                </div>
                <div className="stat-card">
                  <div className="label">Total Trades</div>
                  <div className="value">{selectedResult.total_trades}</div>
                </div>
                <div className="stat-card">
                  <div className="label">Win Rate</div>
                  <div className="value">
                    {selectedResult.total_trades > 0
                      ? ((selectedResult.winning_trades / selectedResult.total_trades) * 100).toFixed(1)
                      : 0}%
                  </div>
                </div>
                <div className="stat-card">
                  <div className="label">Max Drawdown</div>
                  <div className="value negative">{selectedResult.max_drawdown}%</div>
                </div>
                <div className="stat-card">
                  <div className="label">Sharpe Ratio</div>
                  <div className="value">{selectedResult.sharpe_ratio}</div>
                </div>
              </div>

              {/* Trade P&L Chart */}
              {selectedResult.trades && selectedResult.trades.length > 0 && (
                <div style={{ marginTop: 16 }}>
                  <h3 style={{ fontSize: 14, marginBottom: 10, color: 'var(--text-secondary)' }}>Trade P&L</h3>
                  <ResponsiveContainer width="100%" height={200}>
                    <BarChart data={selectedResult.trades.map((t, i) => ({ name: `#${i + 1}`, pnl: +t.pnl.toFixed(2) }))}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#2a2a4a" />
                      <XAxis dataKey="name" tick={{ fill: '#a0a0b0', fontSize: 10 }} />
                      <YAxis tick={{ fill: '#a0a0b0', fontSize: 10 }} />
                      <Tooltip contentStyle={{ background: '#1a1a2e', border: '1px solid #2a2a4a' }} />
                      <Bar dataKey="pnl" fill="#e94560" />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>
          )}

          {/* History */}
          <div className="card">
            <div className="card-header">
              <h2>Backtest History</h2>
            </div>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Strategy</th>
                    <th>Symbol</th>
                    <th>Period</th>
                    <th>Return</th>
                    <th>Trades</th>
                    <th>Sharpe</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {results.length === 0 ? (
                    <tr><td colSpan="7" style={{ textAlign: 'center', color: 'var(--text-secondary)' }}>No backtests yet</td></tr>
                  ) : results.map(r => (
                    <tr key={r.id}>
                      <td>{r.strategy_id}</td>
                      <td>{r.symbol}</td>
                      <td style={{ fontSize: 11 }}>{r.start_date} to {r.end_date}</td>
                      <td style={{ color: r.total_return_pct >= 0 ? 'var(--success)' : 'var(--danger)' }}>{r.total_return_pct}%</td>
                      <td>{r.total_trades}</td>
                      <td>{r.sharpe_ratio}</td>
                      <td>
                        <button className="btn btn-outline btn-sm" onClick={() => viewDetail(r.id)}>View</button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
