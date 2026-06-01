import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SECRET_KEY = "NainpurLobby_Secret_2026"
JSON_PATH = os.path.join(BASE_DIR, "hale-sentry-497209-a7-174340a4a5c3.json")
SPREADSHEET_ID = "10Czn1xF7cdGe-9SL11Ina4cOVOx80tOHb519aPMQIuY"

DRAFT_FILE = os.path.join(BASE_DIR, "draft_changes.json")
BACKUP_FILE = os.path.join(BASE_DIR, "sheets_backup.json")
AUTH_FILE = os.path.join(BASE_DIR, "secret_auth.json")
