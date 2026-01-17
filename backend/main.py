from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root (parent of backend/)
env_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import init_db
from .config import MODEL_NAME

# Import Routers
from .routers import chat, portfolio, analysis

app = FastAPI(title="Agentic Financial Advisor API")

# CORS setup for React Frontend
origins = [
    "http://localhost:5173",
    "http://localhost:5174",
    "http://localhost:5175", # Vite default ports
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    init_db()

@app.get("/")
def read_root():
    return {"message": "Agentic Financial Advisor API is running"}

@app.get("/config")
def get_config():
    return {"model_name": MODEL_NAME}

# Include Routers
app.include_router(chat.router)
app.include_router(portfolio.router)
app.include_router(analysis.router)
