import React, { useState, useEffect } from 'react'
import { brokersAPI } from '../services/api'

export default function Brokers() {
  const [brokers, setBrokers] = useState([])
  const [showConnect, setShowConnect] = useState(null)
  const [form, setForm] = useState({ api_key: '', api_secret: '' })
  const [msg, setMsg] = useState('')

  useEffect(() => { loadBrokers() }, [])

  const loadBrokers = async () => {
    try {
      const res = await brokersAPI.list()
      setBrokers(res.data)
    } catch (err) {
      console.error(err)
    }
  }

  const connect = async (brokerName) => {
    try {
      await brokersAPI.connect({
        broker_name: brokerName,
        api_key: form.api_key,
        api_secret: form.api_secret,
      })
      setMsg(`Connected to ${brokerName}`)
      setShowConnect(null)
      setForm({ api_key: '', api_secret: '' })
      loadBrokers()
    } catch (err) {
      setMsg(`Failed to connect: ${err.response?.data?.detail || 'Error'}`)
    }
  }

  const disconnect = async (brokerName) => {
    try {
      await brokersAPI.disconnect(brokerName)
      setMsg(`Disconnected from ${brokerName}`)
      loadBrokers()
    } catch (err) {
      setMsg('Failed to disconnect')
    }
  }

  const brokerInfo = {
    shoonya: {
      label: 'Shoonya (Finvasia)',
      desc: 'Zero brokerage trading platform by Finvasia. Supports NSE, BSE, NFO.',
      color: '#4caf50',
    },
    upstox: {
      label: 'Upstox',
      desc: 'Discount broker with powerful APIs. OAuth2 authentication required.',
      color: '#7b1fa2',
    },
    trademartonline: {
      label: 'TradeMartonline',
      desc: 'Online trading platform with API access for NSE and BSE.',
      color: '#1565c0',
    },
  }

  return (
    <div>
      <div className="page-header">
        <h1>Broker Integrations</h1>
      </div>

      {msg && <div className="alert alert-info">{msg}</div>}

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(350px, 1fr))', gap: 20 }}>
        {brokers.map(b => {
          const info = brokerInfo[b.name] || { label: b.name, desc: '', color: '#666' }
          return (
            <div key={b.name} className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 16 }}>
                <div>
                  <h2 style={{ fontSize: 18, marginBottom: 4 }}>{info.label}</h2>
                  <p style={{ fontSize: 12, color: 'var(--text-secondary)', margin: 0 }}>{info.desc}</p>
                </div>
                <span className={`badge ${b.connected ? 'badge-success' : 'badge-warning'}`}>
                  {b.connected ? 'Connected' : 'Not Connected'}
                </span>
              </div>

              <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
                <div style={{ width: 8, height: 8, borderRadius: '50%', background: b.enabled ? 'var(--success)' : 'var(--danger)' }} />
                <span style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                  {b.enabled ? 'Enabled in config' : 'Not enabled in config'}
                </span>
              </div>

              {showConnect === b.name ? (
                <div>
                  <div className="form-group">
                    <label>API Key</label>
                    <input value={form.api_key} onChange={(e) => setForm({ ...form, api_key: e.target.value })} placeholder="Enter API Key" />
                  </div>
                  <div className="form-group">
                    <label>API Secret</label>
                    <input type="password" value={form.api_secret} onChange={(e) => setForm({ ...form, api_secret: e.target.value })} placeholder="Enter API Secret" />
                  </div>
                  <div style={{ display: 'flex', gap: 8 }}>
                    <button className="btn btn-success btn-sm" onClick={() => connect(b.name)}>Connect</button>
                    <button className="btn btn-outline btn-sm" onClick={() => setShowConnect(null)}>Cancel</button>
                  </div>
                </div>
              ) : (
                <div style={{ display: 'flex', gap: 8 }}>
                  {b.connected ? (
                    <button className="btn btn-danger btn-sm" onClick={() => disconnect(b.name)}>Disconnect</button>
                  ) : (
                    <button className="btn btn-primary btn-sm" onClick={() => setShowConnect(b.name)}>Connect</button>
                  )}
                </div>
              )}
            </div>
          )
        })}
      </div>

      {/* TradingView Integration */}
      <div className="card" style={{ marginTop: 20 }}>
        <div className="card-header">
          <h2>TradingView Integration</h2>
          <span className="badge badge-info">Webhook</span>
        </div>
        <p style={{ fontSize: 13, color: 'var(--text-secondary)', marginBottom: 12 }}>
          Receive automated trading signals from TradingView alerts via webhook.
        </p>
        <div style={{ background: 'var(--bg-primary)', padding: 16, borderRadius: 8, fontFamily: 'monospace', fontSize: 12, border: '1px solid var(--border)' }}>
          <div style={{ color: 'var(--text-secondary)', marginBottom: 4 }}>Webhook URL:</div>
          <div style={{ color: 'var(--accent)' }}>POST https://your-server:9901/api/v1/tradingview/webhook</div>
          <div style={{ color: 'var(--text-secondary)', marginTop: 12, marginBottom: 4 }}>JSON Payload:</div>
          <pre style={{ color: 'var(--text-primary)', margin: 0 }}>{JSON.stringify({
            secret: "your-webhook-secret",
            action: "BUY",
            symbol: "RELIANCE",
            exchange: "NSE",
            quantity: 10,
          }, null, 2)}</pre>
        </div>
      </div>
    </div>
  )
}
