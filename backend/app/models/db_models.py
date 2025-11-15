"""SQLAlchemy ORM models for database tables."""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class User(Base):
    """User table for authentication and user management."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    strategies = relationship("StrategyDB", back_populates="user")
    trades = relationship("TradeDB", back_populates="user")
    market_data = relationship("MarketDataDB", back_populates="user")


class StrategyDB(Base):
    """Strategy table for storing trading strategies."""
    __tablename__ = "strategies"

    id = Column(String(50), primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    params = Column(JSON, nullable=False)  # Stores StrategyParams as JSON
    metrics = Column(JSON)  # Stores BacktestMetrics as JSON
    generation = Column(Integer, default=0)
    parent_id = Column(String(50), ForeignKey("strategies.id"), nullable=True)
    is_active = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="strategies")
    parent = relationship("StrategyDB", remote_side=[id], backref="children")
    trades = relationship("TradeDB", back_populates="strategy")


class TradeDB(Base):
    """Trade table for storing executed trades."""
    __tablename__ = "trades"

    id = Column(String(50), primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    strategy_id = Column(String(50), ForeignKey("strategies.id"), nullable=True)
    symbol = Column(String(20), nullable=False, index=True)
    trade_type = Column(String(10), nullable=False)  # 'buy' or 'sell'
    quantity = Column(Float, nullable=False)
    price = Column(Float, nullable=False)
    source = Column(String(20), nullable=False)  # 'strategy', 'user_override', 'user_manual'
    user_reasoning = Column(Text)
    pnl = Column(Float)
    pnl_percentage = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="trades")
    strategy = relationship("StrategyDB", back_populates="trades")


class MarketDataDB(Base):
    """Market data table for storing historical price data."""
    __tablename__ = "market_data"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    symbol = Column(String(20), nullable=False, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(Float, nullable=False)

    # Relationships
    user = relationship("User", back_populates="market_data")

    # Unique constraint to prevent duplicate data
    __table_args__ = (
        {"sqlite_autoincrement": True},
    )


class EvolutionHistoryDB(Base):
    """Evolution history table for tracking strategy evolution."""
    __tablename__ = "evolution_history"

    id = Column(Integer, primary_key=True, index=True)
    strategy_id = Column(String(50), ForeignKey("strategies.id"), nullable=False)
    generation = Column(Integer, nullable=False)
    metrics = Column(JSON, nullable=False)  # Stores BacktestMetrics as JSON
    improvement = Column(Float, nullable=False)  # Percentage improvement from parent
    timestamp = Column(DateTime, default=datetime.utcnow)

    # Relationships
    strategy = relationship("StrategyDB", backref="evolution_history")

