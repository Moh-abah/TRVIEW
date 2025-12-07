from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    strategy_configs = relationship("StrategyConfig", back_populates="owner")
    signals = relationship("Signal", back_populates="owner")
    backtest_runs = relationship("BacktestRun", back_populates="owner")

class Symbol(Base):
    __tablename__ = "symbols"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, unique=True, index=True, nullable=False) # e.g., BTCUSDT, AAPL
    market = Column(String, nullable=False) # e.g., Crypto, US_Stocks
    display_name = Column(String)
    is_active = Column(Boolean, default=True)

class IndicatorDefinition(Base):
    __tablename__ = "indicator_definitions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False) # e.g., RSI, MACD, SMA
    description = Column(String)
    default_params = Column(String) # JSON string of default parameters

class StrategyConfig(Base):
    __tablename__ = "strategy_configs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id"))
    timeframe = Column(String, nullable=False) # e.g., 1m, 1h, 1d
    logic_json = Column(String, nullable=False) # JSON string of the logical conditions (AND/OR)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    owner = relationship("User", back_populates="strategy_configs")

class Signal(Base):
    __tablename__ = "signals"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"))
    symbol_id = Column(Integer, ForeignKey("symbols.id"))
    strategy_config_id = Column(Integer, ForeignKey("strategy_configs.id"))
    signal_type = Column(String, nullable=False) # e.g., BUY, SELL
    time_triggered = Column(DateTime(timezone=True), nullable=False)
    price_at_trigger = Column(Float)
    indicator_snapshot = Column(String) # JSON string of indicator values at the time of trigger

    owner = relationship("User", back_populates="signals")
    symbol = relationship("Symbol")
    strategy_config = relationship("StrategyConfig")

class BacktestRun(Base):
    __tablename__ = "backtest_runs"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"))
    strategy_config_id = Column(Integer, ForeignKey("strategy_configs.id"))
    symbol_id = Column(Integer, ForeignKey("symbols.id"))
    start_date = Column(DateTime(timezone=True))
    end_date = Column(DateTime(timezone=True))
    status = Column(String, default="PENDING") # PENDING, RUNNING, COMPLETED, FAILED
    result_summary = Column(String) # JSON string of summary (e.g., win_rate, profit_factor)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    owner = relationship("User", back_populates="backtest_runs")
    strategy_config = relationship("StrategyConfig")
    symbol = relationship("Symbol")

class BacktestTrade(Base):
    __tablename__ = "backtest_trades"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(Integer, ForeignKey("backtest_runs.id"))
    entry_time = Column(DateTime(timezone=True))
    exit_time = Column(DateTime(timezone=True))
    entry_price = Column(Float)
    exit_price = Column(Float)
    profit_loss = Column(Float)
    is_win = Column(Boolean)

    run = relationship("BacktestRun")
