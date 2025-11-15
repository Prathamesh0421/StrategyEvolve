"""Database initialization script with dummy data."""
import sys
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
import json

from app.core.database import engine, SessionLocal, Base
from app.models.db_models import User, StrategyDB, TradeDB, MarketDataDB, EvolutionHistoryDB

try:
    from passlib.context import CryptContext
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    def get_password_hash(password: str) -> str:
        """Hash a password using bcrypt."""
        # Ensure password is a string and encode to bytes for bcrypt
        password_bytes = password.encode('utf-8')
        if len(password_bytes) > 72:
            password_bytes = password_bytes[:72]
        return pwd_context.hash(password_bytes.decode('utf-8'))
except Exception as e:
    print(f"Warning: bcrypt hashing not available ({e}), using simple hash for demo")
    import hashlib
    
    def get_password_hash(password: str) -> str:
        """Simple hash for demo purposes."""
        return hashlib.sha256(password.encode()).hexdigest()


def init_db():
    """Initialize database tables."""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✓ Database tables created successfully")


def create_dummy_user(db: Session) -> User:
    """Create a dummy user."""
    # Check if user already exists
    existing_user = db.query(User).filter(User.username == "demo_user").first()
    if existing_user:
        print("✓ Demo user already exists")
        return existing_user

    print("Creating dummy user...")
    # Use a simple password for demo purposes
    password = "demo123"
    user = User(
        username="demo_user",
        email="demo@strategyevolve.com",
        hashed_password=get_password_hash(password),
        full_name="Demo User",
        is_active=True,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    print(f"✓ Created demo user: {user.username} (password: {password})")
    return user


def create_dummy_stock_data(db: Session, user_id: int):
    """Create dummy stock market data for multiple symbols."""
    symbols = ["AAPL", "GOOGL", "MSFT", "TSLA", "AMZN"]
    
    # Check if data already exists
    existing_data = db.query(MarketDataDB).filter(MarketDataDB.user_id == user_id).first()
    if existing_data:
        print("✓ Dummy stock data already exists")
        return

    print("Creating dummy stock data...")
    
    # Generate 100 days of historical data for each symbol
    base_date = datetime.utcnow() - timedelta(days=100)
    base_prices = {
        "AAPL": 150.0,
        "GOOGL": 140.0,
        "MSFT": 350.0,
        "TSLA": 250.0,
        "AMZN": 130.0
    }
    
    total_records = 0
    for symbol in symbols:
        base_price = base_prices[symbol]
        current_price = base_price
        
        for day in range(100):
            # Simulate realistic daily price movements
            import random
            random.seed(42 + day + hash(symbol))  # Deterministic random
            
            # Daily change between -3% and +3%
            daily_change = random.uniform(-0.03, 0.03)
            open_price = current_price
            high_price = open_price * (1 + abs(daily_change) * random.uniform(0.5, 1.5))
            low_price = open_price * (1 - abs(daily_change) * random.uniform(0.5, 1.5))
            close_price = open_price * (1 + daily_change)
            volume = random.uniform(10000000, 50000000)
            
            current_price = close_price
            
            market_data = MarketDataDB(
                user_id=user_id,
                symbol=symbol,
                timestamp=base_date + timedelta(days=day),
                open=round(open_price, 2),
                high=round(high_price, 2),
                low=round(low_price, 2),
                close=round(close_price, 2),
                volume=round(volume, 0)
            )
            db.add(market_data)
            total_records += 1
    
    db.commit()
    print(f"✓ Created {total_records} market data records for {len(symbols)} symbols")


def create_dummy_strategies(db: Session, user_id: int):
    """Create dummy trading strategies."""
    # Check if strategies already exist
    existing_strategy = db.query(StrategyDB).filter(StrategyDB.user_id == user_id).first()
    if existing_strategy:
        print("✓ Dummy strategies already exist")
        return

    print("Creating dummy strategies...")
    
    strategies = [
        {
            "id": "strategy_001",
            "name": "Conservative Momentum",
            "description": "A conservative momentum-based strategy with tight risk controls",
            "params": {
                "short_window": 10,
                "long_window": 50,
                "stop_loss": 0.02,
                "take_profit": 0.05,
                "position_size": 0.1
            },
            "metrics": {
                "total_return": 0.15,
                "sharpe_ratio": 1.8,
                "max_drawdown": -0.08,
                "win_rate": 0.62,
                "num_trades": 45,
                "avg_trade_return": 0.0033
            },
            "is_active": True
        },
        {
            "id": "strategy_002",
            "name": "Aggressive Growth",
            "description": "High-risk, high-reward strategy focused on capturing large moves",
            "params": {
                "short_window": 5,
                "long_window": 20,
                "stop_loss": 0.05,
                "take_profit": 0.15,
                "position_size": 0.25
            },
            "metrics": {
                "total_return": 0.28,
                "sharpe_ratio": 1.4,
                "max_drawdown": -0.18,
                "win_rate": 0.48,
                "num_trades": 72,
                "avg_trade_return": 0.0039
            },
            "is_active": False
        },
        {
            "id": "strategy_003",
            "name": "Mean Reversion Pro",
            "description": "Mean reversion strategy targeting oversold conditions",
            "params": {
                "short_window": 7,
                "long_window": 30,
                "stop_loss": 0.03,
                "take_profit": 0.08,
                "position_size": 0.15
            },
            "metrics": {
                "total_return": 0.22,
                "sharpe_ratio": 1.9,
                "max_drawdown": -0.10,
                "win_rate": 0.58,
                "num_trades": 58,
                "avg_trade_return": 0.0038
            },
            "is_active": False
        }
    ]
    
    for strat_data in strategies:
        strategy = StrategyDB(
            id=strat_data["id"],
            user_id=user_id,
            name=strat_data["name"],
            description=strat_data["description"],
            params=strat_data["params"],
            metrics=strat_data["metrics"],
            generation=0,
            parent_id=None,
            is_active=strat_data["is_active"],
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db.add(strategy)
    
    db.commit()
    print(f"✓ Created {len(strategies)} dummy strategies")


def create_dummy_trades(db: Session, user_id: int):
    """Create dummy trades."""
    # Check if trades already exist
    existing_trade = db.query(TradeDB).filter(TradeDB.user_id == user_id).first()
    if existing_trade:
        print("✓ Dummy trades already exist")
        return

    print("Creating dummy trades...")
    
    trades = [
        {
            "id": "trade_001",
            "symbol": "AAPL",
            "trade_type": "buy",
            "quantity": 100,
            "price": 148.50,
            "source": "strategy",
            "strategy_id": "strategy_001",
            "pnl": 350.00,
            "pnl_percentage": 2.36
        },
        {
            "id": "trade_002",
            "symbol": "GOOGL",
            "trade_type": "buy",
            "quantity": 50,
            "price": 138.20,
            "source": "strategy",
            "strategy_id": "strategy_001",
            "pnl": -120.00,
            "pnl_percentage": -1.74
        },
        {
            "id": "trade_003",
            "symbol": "MSFT",
            "trade_type": "buy",
            "quantity": 75,
            "price": 345.80,
            "source": "user_manual",
            "strategy_id": None,
            "user_reasoning": "Strong earnings report expected",
            "pnl": 890.00,
            "pnl_percentage": 3.43
        },
        {
            "id": "trade_004",
            "symbol": "TSLA",
            "trade_type": "buy",
            "quantity": 40,
            "price": 248.30,
            "source": "strategy",
            "strategy_id": "strategy_002",
            "pnl": 620.00,
            "pnl_percentage": 6.24
        },
        {
            "id": "trade_005",
            "symbol": "AMZN",
            "trade_type": "buy",
            "quantity": 80,
            "price": 128.75,
            "source": "user_override",
            "strategy_id": "strategy_001",
            "user_reasoning": "Market oversold, good entry point",
            "pnl": 280.00,
            "pnl_percentage": 2.71
        }
    ]
    
    base_time = datetime.utcnow() - timedelta(days=30)
    
    for idx, trade_data in enumerate(trades):
        trade = TradeDB(
            id=trade_data["id"],
            user_id=user_id,
            strategy_id=trade_data.get("strategy_id"),
            symbol=trade_data["symbol"],
            trade_type=trade_data["trade_type"],
            quantity=trade_data["quantity"],
            price=trade_data["price"],
            source=trade_data["source"],
            user_reasoning=trade_data.get("user_reasoning"),
            pnl=trade_data.get("pnl"),
            pnl_percentage=trade_data.get("pnl_percentage"),
            timestamp=base_time + timedelta(days=idx * 6)
        )
        db.add(trade)
    
    db.commit()
    print(f"✓ Created {len(trades)} dummy trades")


def initialize_with_dummy_data():
    """Initialize database with all dummy data."""
    print("\n" + "="*60)
    print("DATABASE INITIALIZATION")
    print("="*60 + "\n")
    
    # Initialize database tables
    init_db()
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Create dummy user
        user = create_dummy_user(db)
        
        # Create dummy stock data
        create_dummy_stock_data(db, user.id)
        
        # Create dummy strategies
        create_dummy_strategies(db, user.id)
        
        # Create dummy trades
        create_dummy_trades(db, user.id)
        
        print("\n" + "="*60)
        print("✓ DATABASE INITIALIZATION COMPLETE!")
        print("="*60)
        print("\nLogin credentials:")
        print("  Username: demo_user")
        print("  Password: demo123")
        print("  Email: demo@strategyevolve.com")
        print("\n" + "="*60 + "\n")
        
    except Exception as e:
        print(f"\n✗ Error during initialization: {str(e)}")
        db.rollback()
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    initialize_with_dummy_data()

