import React from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import Layout from './components/Layout'
import Login from './pages/Login'
import Register from './pages/Register'
import VerifyOTP from './pages/VerifyOTP'
import Dashboard from './pages/Dashboard'
import Trading from './pages/Trading'
import Backtest from './pages/Backtest'
import Strategies from './pages/Strategies'
import Brokers from './pages/Brokers'
import AdminPanel from './pages/AdminPanel'

function PrivateRoute({ children }) {
  const token = localStorage.getItem('m2m_token')
  return token ? children : <Navigate to="/login" />
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/verify-otp" element={<VerifyOTP />} />
        <Route path="/" element={<PrivateRoute><Layout /></PrivateRoute>}>
          <Route index element={<Dashboard />} />
          <Route path="trading" element={<Trading />} />
          <Route path="backtest" element={<Backtest />} />
          <Route path="strategies" element={<Strategies />} />
          <Route path="brokers" element={<Brokers />} />
          <Route path="admin" element={<AdminPanel />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
