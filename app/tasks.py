from .celery_app import celery_app
from . import crud, database, models, schemas
from .indicator_engine import IndicatorEngine
from .strategy_engine import StrategyEngine
from .data_ingestion import get_historical_data
from sqlalchemy.orm import Session
import json
from datetime import datetime

# --- Global Engines (Initialized once per worker) ---
indicator_engine = IndicatorEngine()
strategy_engine = StrategyEngine()

@celery_app.task(name="backtest_task")
def backtest_task(run_id: int):
    """
    Task to run a backtest for a specific configuration.
    """
    db: Session = database.SessionLocal()
    try:
        # 1. Retrieve the BacktestRun and related StrategyConfig
        db_run = db.query(models.BacktestRun).filter(models.BacktestRun.id == run_id).first()
        if not db_run:
            return {"status": "FAILED", "reason": f"BacktestRun ID {run_id} not found."}

        # Update status to RUNNING
        crud.update_backtest_run_status(db, run_id, "RUNNING")

        strategy_config = db_run.strategy_config
        symbol = db_run.symbol

        # 2. Get historical data
        # NOTE: This is a placeholder. In a real app, this would fetch data from a fast source (e.g., Parquet files or a TimescaleDB)
        historical_data = get_historical_data(
            symbol=symbol.symbol,
            timeframe=strategy_config.timeframe,
            start_date=db_run.start_date,
            end_date=db_run.end_date
        )

        if historical_data.empty:
            crud.update_backtest_run_status(db, run_id, "FAILED", "No historical data found.")
            return {"status": "FAILED", "reason": "No historical data."}

        # 3. Run the backtest simulation
        logic_config = json.loads(strategy_config.logic_json)
        
        # This is a simplified simulation loop
        trades = []
        for index, row in historical_data.iterrows():
            # Calculate indicators for the current candle
            # In a real backtest, indicators are calculated on the full historical dataset up to the current point
            # For simplicity here, we'll assume the historical_data already has the necessary indicator columns
            
            # Evaluate strategy
            signal_type = strategy_engine.evaluate_strategy_on_candle(
                candle_data=row,
                logic_config=logic_config
            )

            if signal_type:
                # Placeholder for trade execution logic
                # In a real scenario, this would track entry/exit, P&L, etc.
                trade_data = schemas.BacktestTrade(
                    entry_time=index.to_pydatetime(),
                    exit_time=index.to_pydatetime(), # Simplified
                    entry_price=row['Close'],
                    exit_price=row['Close'] * (1.01 if signal_type == 'BUY' else 0.99), # Simplified P&L
                    profit_loss=row['Close'] * 0.01, # Simplified
                    is_win=True
                )
                crud.create_backtest_trade(db, run_id, trade_data)
                trades.append(trade_data)

        # 4. Calculate summary and update DB
        summary = {
            "total_trades": len(trades),
            "win_rate": 0.5, # Placeholder
            "profit_factor": 1.1 # Placeholder
        }
        crud.update_backtest_run_status(db, run_id, "COMPLETED", json.dumps(summary))

        return {"status": "COMPLETED", "summary": summary}

    except Exception as e:
        crud.update_backtest_run_status(db, run_id, "FAILED", str(e))
        raise
    finally:
        db.close()

@celery_app.task(name="start_live_data_stream")
def start_live_data_stream():
    """
    Task to start and maintain the live data stream (e.g., Binance WebSocket).
    This task should run continuously.
    """
    # This task would typically start a separate process or an async loop
    # that connects to the Binance WebSocket and pushes data to Redis/WebSocketManager.
    print("Starting live data stream task...")
    # Placeholder for the actual data stream logic
    # from .data_ingestion import start_binance_websocket
    # start_binance_websocket()
    return {"status": "STARTED"}
