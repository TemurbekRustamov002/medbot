from os import getenv
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = getenv("BOT_TOKEN", "8538861236:AAFu_83rp9B6Bkj9y2OpVXW1n7XDM01VvXE")
ADMIN_ID = getenv("ADMIN_ID", "7728111589")

# Freemium limits
FREE_SEARCH_LIMIT = 5
FREE_QUIZ_LIMIT = 3

# Database path
DB_PATH = "data/medical_bot.db"

# Medical Sources
MEDICAL_SOURCES = [
    "Oxford Medical Dictionary",
    "PubMed Central",
    "WHO Guidelines",
    "Merck Manuals"
]
