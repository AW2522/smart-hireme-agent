import os
from dotenv import load_dotenv

# Load all environment variables from .env
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID")
ADZUNA_APP_KEY = os.getenv("ADZUNA_APP_KEY")
ADZUNA_COUNTRY = os.getenv("ADZUNA_COUNTRY", "gb")

# Check if any of the first three keys are missing
missing_keys = []
if not OPENAI_API_KEY:
    missing_keys.append("OPENAI_API_KEY")
if not ADZUNA_APP_ID:
    missing_keys.append("ADZUNA_APP_ID")
if not ADZUNA_APP_KEY:
    missing_keys.append("ADZUNA_APP_KEY")

if missing_keys:
    raise EnvironmentError(f"Missing required environment variables: {', '.join(missing_keys)}")
