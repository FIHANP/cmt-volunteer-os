import os
from dotenv import load_dotenv

load_dotenv()

DB_PATH = "volunteer_data.db"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
RAW_DATA_PATH = "data/raw/members_raw.csv"
