import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///analytics.db")

# App settings
APP_TITLE = "COGNIDATA — LLM Powered Data Analyst"
APP_LAYOUT = "wide"

# AI settings
DEFAULT_MODEL = "gpt-3.5-turbo"
MAX_TOKENS = 2000
TEMPERATURE = 0.1

# Data settings
MAX_UPLOAD_SIZE = 200  # MB
SUPPORTED_FORMATS = ["csv", "xlsx", "json"]
