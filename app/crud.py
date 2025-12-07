from sqlalchemy.orm import Session
from . import models, schemas
from .auth import get_password_hash

# --- User CRUD ---
def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = get_password_hash(user.password)
    db_user = models.User(email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# --- Symbol CRUD ---
def get_symbols(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Symbol).offset(skip).limit(limit).all()

# --- Strategy Config CRUD ---
def get_user_strategies(db: Session, user_id: int):
    return db.query(models.StrategyConfig).filter(models.StrategyConfig.owner_id == user_id).all()

def create_strategy_config(db: Session, strategy: schemas.StrategyConfigCreate, user_id: int):
    db_strategy = models.StrategyConfig(**strategy.model_dump(), owner_id=user_id)
    db.add(db_strategy)
    db.commit()
    db.refresh(db_strategy)
    return db_strategy

# --- Backtest Run CRUD ---
def create_backtest_run(db: Session, run_data: schemas.BacktestRunCreate, user_id: int):
    db_run = models.BacktestRun(**run_data.model_dump(), owner_id=user_id, status="PENDING")
    db.add(db_run)
    db.commit()
    db.refresh(db_run)
    return db_run

def update_backtest_run_status(db: Session, run_id: int, status: str, result_summary: str = None):
    db_run = db.query(models.BacktestRun).filter(models.BacktestRun.id == run_id).first()
    if db_run:
        db_run.status = status
        if result_summary:
            db_run.result_summary = result_summary
        db.commit()
        db.refresh(db_run)
    return db_run

def create_backtest_trade(db: Session, run_id: int, trade_data: schemas.BacktestTrade):
    db_trade = models.BacktestTrade(**trade_data.model_dump(), run_id=run_id)
    db.add(db_trade)
    db.commit()
    db.refresh(db_trade)
    return db_trade
