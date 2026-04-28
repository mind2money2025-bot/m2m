import React, { useState } from 'react'
import { useNavigate, useLocation, Link } from 'react-router-dom'
import { authAPI } from '../services/api'

export default function VerifyOTP() {
  const navigate = useNavigate()
  const location = useLocation()
  const { email = '', purpose = 'login' } = location.state || {}
  const [otp, setOtp] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [resent, setResent] = useState(false)

  const handleVerify = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const res = await authAPI.verifyOTP({ email, otp, purpose })
      localStorage.setItem('m2m_token', res.data.access_token)
      localStorage.setItem('m2m_user', JSON.stringify({
        user_id: res.data.user_id,
        username: res.data.username,
        is_admin: res.data.is_admin,
      }))
      navigate('/')
    } catch (err) {
      setError(err.response?.data?.detail || 'Invalid OTP')
    } finally {
      setLoading(false)
    }
  }

  const handleResend = async () => {
    try {
      await authAPI.resendOTP({ email, purpose })
      setResent(true)
      setTimeout(() => setResent(false), 5000)
    } catch (err) {
      setError('Failed to resend OTP')
    }
  }

  if (!email) {
    return (
      <div className="auth-page">
        <div className="auth-card">
          <h1>Invalid Request</h1>
          <p>No email found. Please <Link to="/login">login</Link> again.</p>
        </div>
      </div>
    )
  }

  return (
    <div className="auth-page">
      <div className="auth-card">
        <h1>Verify OTP</h1>
        <p>Enter the OTP sent to <strong>{email}</strong></p>
        {error && <div className="alert alert-danger">{error}</div>}
        {resent && <div className="alert alert-success">OTP resent successfully!</div>}
        <form onSubmit={handleVerify}>
          <div className="form-group">
            <label>OTP Code</label>
            <input
              type="text"
              value={otp}
              onChange={(e) => setOtp(e.target.value)}
              placeholder="Enter 6-digit OTP"
              maxLength={6}
              style={{ textAlign: 'center', fontSize: 24, letterSpacing: 8 }}
              required
            />
          </div>
          <button className="btn btn-primary" type="submit" disabled={loading}>
            {loading ? 'Verifying...' : 'Verify OTP'}
          </button>
        </form>
        <div className="auth-links" style={{ marginTop: 16 }}>
          <button onClick={handleResend} style={{ background: 'none', color: 'var(--accent)', border: 'none', cursor: 'pointer' }}>
            Resend OTP
          </button>
        </div>
      </div>
    </div>
  )
}
