# Database Setup Guide

## SQLite Integration

This project now uses **SQLite** as the database backend instead of PostgreSQL. This makes it easier to set up and run without requiring external database services.

## Database Configuration

The database configuration is located in `app/core/config.py`:

```python
database_url: str = "sqlite:///./strategyevolve.db"
```

The database file (`strategyevolve.db`) will be created in the `backend` directory.

## Database Models

All database models are defined using SQLAlchemy ORM in `app/models/db_models.py`:

- **User** - User authentication and profile information
- **StrategyDB** - Trading strategies with parameters and metrics
- **TradeDB** - Executed trades with P&L tracking
- **MarketDataDB** - Historical stock market data (OHLCV)
- **EvolutionHistoryDB** - Strategy evolution tracking

## Initialization with Dummy Data

### Quick Start

To initialize the database with dummy data, run:

```bash
cd backend
source venv/bin/activate
python -m app.core.init_db
```

### What Gets Created

The initialization script creates:

1. **Demo User**
   - Username: `demo_user`
   - Password: `demo123`
   - Email: `demo@strategyevolve.com`

2. **Stock Market Data**
   - 100 days of historical data for 5 symbols:
     - AAPL (Apple)
     - GOOGL (Google)
     - MSFT (Microsoft)
     - TSLA (Tesla)
     - AMZN (Amazon)
   - Total: 500 OHLCV data points

3. **Trading Strategies**
   - Conservative Momentum (Active)
   - Aggressive Growth
   - Mean Reversion Pro

4. **Sample Trades**
   - 5 demo trades with P&L information
   - Mix of strategy-generated and user-initiated trades

## Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME,
    updated_at DATETIME
);
```

### Strategies Table
```sql
CREATE TABLE strategies (
    id VARCHAR(50) PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    name VARCHAR(100) NOT NULL,
    description TEXT,
    params JSON NOT NULL,
    metrics JSON,
    generation INTEGER DEFAULT 0,
    parent_id VARCHAR(50) REFERENCES strategies(id),
    is_active BOOLEAN DEFAULT FALSE,
    created_at DATETIME,
    updated_at DATETIME
);
```

### Trades Table
```sql
CREATE TABLE trades (
    id VARCHAR(50) PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    strategy_id VARCHAR(50) REFERENCES strategies(id),
    symbol VARCHAR(20) NOT NULL,
    trade_type VARCHAR(10) NOT NULL,
    quantity FLOAT NOT NULL,
    price FLOAT NOT NULL,
    source VARCHAR(20) NOT NULL,
    user_reasoning TEXT,
    pnl FLOAT,
    pnl_percentage FLOAT,
    timestamp DATETIME
);
```

### Market Data Table
```sql
CREATE TABLE market_data (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    symbol VARCHAR(20) NOT NULL,
    timestamp DATETIME NOT NULL,
    open FLOAT NOT NULL,
    high FLOAT NOT NULL,
    low FLOAT NOT NULL,
    close FLOAT NOT NULL,
    volume FLOAT NOT NULL
);
```

## Accessing the Database

### Using Python/SQLAlchemy

```python
from app.core.database import SessionLocal
from app.models.db_models import User, StrategyDB, TradeDB

# Create a database session
db = SessionLocal()

try:
    # Query users
    users = db.query(User).all()
    
    # Query strategies
    strategies = db.query(StrategyDB).filter(StrategyDB.is_active == True).all()
    
    # Query trades
    trades = db.query(TradeDB).filter(TradeDB.symbol == "AAPL").all()
finally:
    db.close()
```

### Using SQLite CLI

```bash
# Open the database
sqlite3 strategyevolve.db

# List all tables
.tables

# View user data
SELECT * FROM users;

# View strategies
SELECT id, name, is_active FROM strategies;

# View market data
SELECT symbol, timestamp, close FROM market_data LIMIT 10;

# Exit
.quit
```

## Resetting the Database

To completely reset and reinitialize the database:

```bash
cd backend
rm strategyevolve.db  # Delete the existing database
python -m app.core.init_db  # Reinitialize with dummy data
```

## Running the Server

After database initialization, start the FastAPI server:

```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The server will automatically create database tables on startup if they don't exist.

## API Endpoints

With the database initialized, you can access these endpoints:

- `GET /api/strategies` - List all strategies
- `GET /api/trades` - List all trades
- `GET /api/market/{symbol}` - Get market data for a symbol
- `GET /api/evolution` - View strategy evolution history

## Troubleshooting

### Database Locked Error

If you get a "database is locked" error:
- Make sure no other processes are accessing the database
- Check that the database file has proper permissions
- Restart the server

### Missing Dependencies

If you get import errors:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### bcrypt Compatibility

This project requires `bcrypt<4.0.0` for compatibility with `passlib`. This is already specified in `requirements.txt`.

## Migration from PostgreSQL

If you were previously using PostgreSQL, the following changes were made:

1. Updated `app/core/config.py`:
   - Changed `database_url` from PostgreSQL to SQLite
   
2. Updated `app/core/database.py`:
   - Added SQLite-specific `connect_args` with `check_same_thread=False`
   
3. Removed `psycopg2-binary` from `requirements.txt`

4. Created SQLAlchemy ORM models in `app/models/db_models.py`

All data now uses SQLite's native types, which are automatically handled by SQLAlchemy.

