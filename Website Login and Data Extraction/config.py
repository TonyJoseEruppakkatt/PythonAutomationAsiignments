
import os
from pathlib import Path
from dotenv import load_dotenv

# Get the folder where config.py is located
BASE_DIR = Path(__file__).resolve().parent

# Load the .env file from the project folder
ENV_FILE = BASE_DIR / ".env"

load_dotenv(ENV_FILE, override=True)

WEBSITE_URL = os.getenv("WEBSITE_URL", "").strip()
USERNAME = os.getenv("USERNAME", "").strip()
PASSWORD = os.getenv("PASSWORD", "").strip()

if not WEBSITE_URL or not USERNAME or not PASSWORD:
    raise ValueError("Missing website configuration or credentials!")

print("Configuration loaded successfully.")
print("Website:", WEBSITE_URL)
print("Username:", USERNAME)
print("Password loaded:", bool(PASSWORD))
