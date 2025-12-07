from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from . import models, schemas, database, crud, auth
from .database import engine, get_db
from .celery_app import celery_app
from .websocket_manager import WebSocketManager
from .tasks import start_live_data_stream # Import the task

# Create all database tables (if they don't exist)
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Trading Platform Backend",
    description="High-performance backend for technical analysis and trading platform using FastAPI and WebSocket.",
    version="1.0.0"
)

# Initialize WebSocket Manager
manager = WebSocketManager()

# --- Dependency for current user ---
def get_current_user(token: str = Depends(auth.oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    return auth.get_current_user(db, token, credentials_exception)

# --- Root Endpoint ---
@app.get("/")
def read_root():
    return {"message": "Welcome to the Trading Platform Backend"}

# --- Authentication Endpoints ---
@app.post("/token", response_model=schemas.Token)
def login_for_access_token(form_data: auth.OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = auth.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = auth.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/users/", response_model=schemas.User)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_user(db=db, user=user)

@app.get("/users/me/", response_model=schemas.User)
def read_users_me(current_user: schemas.User = Depends(get_current_user)):
    return current_user

# --- Symbol Endpoints ---
@app.get("/symbols/", response_model=List[schemas.Symbol])
def read_symbols(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    symbols = crud.get_symbols(db, skip=skip, limit=limit)
    return symbols

# --- Strategy Endpoints (CRUD) ---
@app.post("/strategies/", response_model=schemas.StrategyConfig)
def create_strategy(strategy: schemas.StrategyConfigCreate, current_user: schemas.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.create_strategy_config(db=db, strategy=strategy, user_id=current_user.id)

@app.get("/strategies/", response_model=List[schemas.StrategyConfig])
def read_strategies(current_user: schemas.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.get_user_strategies(db=db, user_id=current_user.id)

# --- Backtest Endpoint ---
@app.post("/backtest/", response_model=schemas.BacktestRun)
def run_backtest(run_data: schemas.BacktestRunCreate, current_user: schemas.User = Depends(get_current_user), db: Session = Depends(get_db)):
    # 1. Create the BacktestRun entry in DB
    db_run = crud.create_backtest_run(db=db, run_data=run_data, user_id=current_user.id)

    # 2. Dispatch the heavy task to Celery
    # The actual backtest logic will be in app/tasks.py
    # backtest_task.delay(db_run.id) # Assuming a backtest_task exists

    return db_run

# --- WebSocket Endpoint ---
@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: int):
    await manager.connect(websocket, client_id)
    try:
        while True:
            # Keep the connection alive, waiting for messages from the client
            # The client might send a message to subscribe to a specific symbol/strategy
            data = await websocket.receive_text()
            # Process subscription request or other client messages here
            # For now, we just log the received message
            print(f"Received message from client {client_id}: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket, client_id)
        print(f"Client #{client_id} disconnected")

# --- Startup/Shutdown Events ---
@app.on_event("startup")
async def startup_event():
    # Start the live data stream task on startup
    # This task will run in the background (e.g., using Celery or a separate process)
    # For simplicity, we'll assume it's a Celery task that runs continuously
    # start_live_data_stream.delay()
    pass

@app.on_event("shutdown")
def shutdown_event():
    # Clean up resources if necessary
    pass
