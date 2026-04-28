import React, { useEffect, useRef } from 'react'
import { createChart } from 'lightweight-charts'

export default function TradingViewChart({ symbol = 'RELIANCE', data = [] }) {
  const chartRef = useRef(null)
  const chartInstanceRef = useRef(null)

  useEffect(() => {
    if (!chartRef.current) return

    const chart = createChart(chartRef.current, {
      layout: {
        background: { color: '#0a0a1a' },
        textColor: '#a0a0b0',
      },
      grid: {
        vertLines: { color: '#1a1a2e' },
        horzLines: { color: '#1a1a2e' },
      },
      crosshair: {
        mode: 0,
      },
      rightPriceScale: {
        borderColor: '#2a2a4a',
      },
      timeScale: {
        borderColor: '#2a2a4a',
        timeVisible: true,
      },
      width: chartRef.current.clientWidth,
      height: 400,
    })

    const candleSeries = chart.addCandlestickSeries({
      upColor: '#00c853',
      downColor: '#ff1744',
      borderDownColor: '#ff1744',
      borderUpColor: '#00c853',
      wickDownColor: '#ff1744',
      wickUpColor: '#00c853',
    })

    // Generate sample data if none provided
    const chartData = data.length > 0 ? data : generateSampleData(symbol)
    candleSeries.setData(chartData)

    const volumeSeries = chart.addHistogramSeries({
      color: '#2196f3',
      priceFormat: { type: 'volume' },
      priceScaleId: '',
    })

    volumeSeries.priceScale().applyOptions({
      scaleMargins: { top: 0.8, bottom: 0 },
    })

    const volData = chartData.map(d => ({
      time: d.time,
      value: Math.floor(Math.random() * 5000000) + 100000,
      color: d.close >= d.open ? 'rgba(0,200,83,0.3)' : 'rgba(255,23,68,0.3)',
    }))
    volumeSeries.setData(volData)

    chart.timeScale().fitContent()
    chartInstanceRef.current = chart

    const handleResize = () => {
      if (chartRef.current) {
        chart.applyOptions({ width: chartRef.current.clientWidth })
      }
    }
    window.addEventListener('resize', handleResize)

    return () => {
      window.removeEventListener('resize', handleResize)
      chart.remove()
    }
  }, [symbol, data])

  return (
    <div>
      <div style={{ padding: '10px 0', color: 'var(--text-secondary)', fontSize: 13 }}>
        {symbol} - NSE | Candlestick Chart
      </div>
      <div ref={chartRef} className="chart-container" />
    </div>
  )
}

function generateSampleData(symbol) {
  const data = []
  let basePrice = 1500 + (symbol.charCodeAt(0) * 10)
  const now = new Date()
  for (let i = 200; i >= 0; i--) {
    const d = new Date(now)
    d.setDate(d.getDate() - i)
    if (d.getDay() === 0 || d.getDay() === 6) continue
    const change = (Math.random() - 0.48) * basePrice * 0.03
    const open = basePrice
    const close = basePrice + change
    const high = Math.max(open, close) + Math.random() * basePrice * 0.01
    const low = Math.min(open, close) - Math.random() * basePrice * 0.01
    data.push({
      time: d.toISOString().split('T')[0],
      open: +open.toFixed(2),
      high: +high.toFixed(2),
      low: +low.toFixed(2),
      close: +close.toFixed(2),
    })
    basePrice = close
  }
  return data
}
