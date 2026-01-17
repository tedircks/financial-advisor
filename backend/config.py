import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
env_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

# AI Model Configuration
MODEL_NAME = os.getenv("GEMINI_MODEL_NAME", "gemini-3-pro-preview")

# Financial Data API Configuration
FMP_API_KEY = os.getenv("FMP_API_KEY", "")
