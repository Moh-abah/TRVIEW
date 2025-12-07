from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

# --- User Schemas ---
class UserBase(BaseModel):
    email: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

# --- Token Schemas ---
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

# --- Symbol Schemas ---
class SymbolBase(BaseModel):
    symbol: str
    market: str
    display_name: Optional[str] = None

class SymbolCreate(SymbolBase):
    pass

class Symbol(SymbolBase):
    id: int
    is_active: bool

    class Config:
        from_attributes = True

# --- Indicator Schemas ---
class IndicatorDefinitionBase(BaseModel):
    name: str
    description: Optional[str] = None
    default_params: Optional[str] = None

class IndicatorDefinition(IndicatorDefinitionBase):
    id: int

    class Config:
        from_attributes = True

# --- Strategy Schemas ---
class StrategyConfigBase(BaseModel):
    name: str
    timeframe: str
    logic_json: str
    is_active: bool = True

class StrategyConfigCreate(StrategyConfigBase):
    pass

class StrategyConfig(StrategyConfigBase):
    id: int
    owner_id: int
    created_at: datetime

    class Config:
        from_attributes = True

# --- Signal Schemas ---
class SignalBase(BaseModel):
    symbol_id: int
    strategy_config_id: int
    signal_type: str
    time_triggered: datetime
    price_at_trigger: float
    indicator_snapshot: str

class Signal(SignalBase):
    id: int
    owner_id: int

    class Config:
        from_attributes = True

# --- Backtest Schemas ---
class BacktestRunBase(BaseModel):
    strategy_config_id: int
    symbol_id: int
    start_date: datetime
    end_date: datetime

class BacktestRunCreate(BacktestRunBase):
    pass

class BacktestRun(BacktestRunBase):
    id: int
    owner_id: int
    status: str
    result_summary: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class BacktestTrade(BaseModel):
    entry_time: datetime
    exit_time: datetime
    entry_price: float
    exit_price: float
    profit_loss: float
    is_win: bool

    class Config:
        from_attributes = True
