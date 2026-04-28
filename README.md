# M2M Trading Platform

**Version:** v0.0.1

Automated demo trading, backtesting, and real trading platform for NSE exchange. Deployable on Linux servers with web-based access.

## Features

- **Demo Trading** - Practice trading with virtual money (₹10,00,000 starting balance)
- **Backtesting** - Test strategies on historical data with detailed analytics
- **Real Trading** - Connect to live brokers for actual trading
- **TradingView Integration** - Receive signals via webhook
- **User Authentication** - Email OTP-based 2FA authentication
- **Admin Panel** - Manage users, view all trades/orders/positions
- **Interactive Charts** - Candlestick charts with volume overlay

## Broker Integrations

| Broker | Type | Status |
|--------|------|--------|
| Shoonya (Finvasia) | API | Ready |
| Upstox | OAuth2 | Ready |
| TradeMartonline | API | Ready |
| TradingView | Webhook | Ready |

## Tech Stack

- **Backend:** Python 3.12, FastAPI, SQLAlchemy, SQLite
- **Frontend:** React 18, Vite, lightweight-charts, Recharts
- **Deployment:** Docker, docker-compose

## Quick Start

### Prerequisites

- Python 3.12+
- Node.js 20+
- npm

### Local Development

```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 9901 --reload

# Frontend (separate terminal)
cd frontend
npm install
npm run dev
```

### Docker Deployment

```bash
docker-compose up -d --build
```

Access at: `http://your-server:9901`

### Default Admin Account

- **Email:** admin@m2mtrading.app
- **Password:** admin123

> Change the default admin password after first login.

## Configuration

All configuration is in the `data/` folder:

| File | Description |
|------|-------------|
| `data/config.yaml` | Main application config (port, email, brokers, etc.) |
| `data/strategies.yaml` | Available trading strategies and parameters |
| `data/watchlist.yaml` | Default watchlists and symbols |

### Key Configuration

```yaml
# data/config.yaml
app:
  port: 9901              # Server port
  secret_key: "change-me" # JWT secret key

email:
  smtp_host: "smtp.gmail.com"
  smtp_user: "your-email@gmail.com"
  smtp_password: "app-password"

brokers:
  shoonya:
    enabled: true
    api_key: "your-api-key"
  upstox:
    enabled: true
    api_key: "your-api-key"
```

## API Documentation

- Swagger UI: `http://your-server:9901/api/docs`
- ReDoc: `http://your-server:9901/api/redoc`

## Project Structure

```
m2m/
├── backend/
│   ├── app/
│   │   ├── api/endpoints/     # API routes
│   │   ├── core/              # Config, DB, security, email
│   │   ├── models/            # SQLAlchemy models
│   │   ├── services/          # Broker integrations
│   │   └── main.py            # FastAPI app entry point
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/        # Reusable components
│   │   ├── pages/             # Page components
│   │   ├── services/          # API client
│   │   └── styles/            # CSS
│   └── package.json
├── data/                      # Configuration files
├── logs/                      # Application logs
├── Dockerfile
├── docker-compose.yml
├── VERSION
└── CHANGELOG.md
```

## Version History

See [CHANGELOG.md](CHANGELOG.md) for details.

## License

Private - All rights reserved.
