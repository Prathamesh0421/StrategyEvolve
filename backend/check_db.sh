#!/bin/bash

# Quick database status checker
echo "========================================"
echo "StrategyEvolve Database Status"
echo "========================================"
echo ""

# Check if database file exists
if [ -f "strategyevolve.db" ]; then
    echo "✓ Database file exists"
    DB_SIZE=$(du -h strategyevolve.db | cut -f1)
    echo "  Size: $DB_SIZE"
    echo ""
    
    # Activate virtual environment and check contents
    source venv/bin/activate 2>/dev/null
    
    if [ $? -eq 0 ]; then
        echo "✓ Virtual environment activated"
        echo ""
        
        # Quick Python check
        python3 << EOF
from app.core.database import SessionLocal
from app.models.db_models import User, StrategyDB, TradeDB, MarketDataDB

db = SessionLocal()
try:
    users = db.query(User).count()
    strategies = db.query(StrategyDB).count()
    trades = db.query(TradeDB).count()
    market_data = db.query(MarketDataDB).count()
    
    print(f"Database Contents:")
    print(f"  Users: {users}")
    print(f"  Strategies: {strategies}")
    print(f"  Trades: {trades}")
    print(f"  Market Data: {market_data}")
    print("")
    
    if users > 0:
        user = db.query(User).first()
        print(f"Demo User:")
        print(f"  Username: {user.username}")
        print(f"  Email: {user.email}")
        print(f"  Active: {'Yes' if user.is_active else 'No'}")
        print("")
        print("✓ Database is initialized and ready!")
    else:
        print("⚠ Database is empty. Run: python -m app.core.init_db")
finally:
    db.close()
EOF
    else
        echo "⚠ Virtual environment not found"
        echo "  Run: python3 -m venv venv"
    fi
else
    echo "✗ Database file not found"
    echo ""
    echo "To initialize the database, run:"
    echo "  source venv/bin/activate"
    echo "  python -m app.core.init_db"
fi

echo ""
echo "========================================"

