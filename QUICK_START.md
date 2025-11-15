# Quick Start Guide - StrategyEvolve with SQLite

## 🚀 One-Time Setup

```bash
# 1. Navigate to backend directory
cd backend

# 2. Create virtual environment
python3 -m venv venv

# 3. Activate virtual environment
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Initialize database with dummy data
python -m app.core.init_db
```

## 🎯 Running the Application

### Start Backend Server
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Start Frontend (in a new terminal)
```bash
cd frontend
npm install  # First time only
npm run dev
```

## 🔑 Login Credentials

```
Username: demo_user
Password: demo123
```

## 📊 What's Included

- **1 Demo User** - Pre-configured for testing
- **3 Trading Strategies** - With realistic backtesting metrics
- **5 Sample Trades** - Demonstrating P&L tracking
- **500 Market Data Points** - 100 days of data for 5 stocks (AAPL, GOOGL, MSFT, TSLA, AMZN)

## 🌐 Access Points

- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Frontend**: http://localhost:5173

## 📦 Database

- **Type**: SQLite
- **Location**: `backend/strategyevolve.db`
- **Size**: ~152 KB

## 🔄 Reset Database

```bash
cd backend
rm strategyevolve.db
python -m app.core.init_db
```

## ✅ Verify Setup

Check if everything is working:

```bash
# Test backend imports
cd backend
source venv/bin/activate
python -c "from app.main import app; print('✓ Backend OK')"

# Check database
python -c "from app.core.database import SessionLocal; from app.models.db_models import User; db = SessionLocal(); print(f'✓ Users: {db.query(User).count()}'); db.close()"
```

## 🛠️ Common Issues

### Virtual Environment Not Activated
**Symptom**: Import errors  
**Solution**: Run `source venv/bin/activate` (macOS/Linux) or `venv\Scripts\activate` (Windows)

### Port Already in Use
**Symptom**: Cannot start server  
**Solution**: Change port with `--port 8001` or kill existing process

### Database Locked
**Symptom**: Database is locked error  
**Solution**: Restart the server

## 📚 Documentation

- `SQLITE_MIGRATION_SUMMARY.md` - Complete migration details
- `backend/DATABASE_SETUP.md` - Database schema and setup
- `backend/app/models/db_models.py` - ORM models reference

## 🎓 Next Steps

1. Login to the application
2. Explore trading strategies
3. View historical trades
4. Check market data visualization
5. Test strategy evolution features

---

**Ready to trade!** 🚀📈

