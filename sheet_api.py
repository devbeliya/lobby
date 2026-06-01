# sheet_api.py - (सिर्फ Google Sheet से जुड़ने का काम करेगा)
import os
import gspread
import pandas as pd
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# आपकी चाबी का एकदम सही नाम
JSON_FILE_NAME = "hale-sentry-497209-a7-174340a4a5c3.json"
JSON_PATH = os.path.join(BASE_DIR, JSON_FILE_NAME)
SPREADSHEET_ID = "10Czn1xF7cdGe-9SL11Ina4cOVOx80tOHb519aPMQIuY"

def get_sheet_data(sheet_name):
    try:
        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        creds = ServiceAccountCredentials.from_json_keyfile_name(JSON_PATH, scope)
        client = gspread.authorize(creds)
        sheet = client.open_by_key(SPREADSHEET_ID).worksheet(sheet_name)
        data = sheet.get_all_records()
        return pd.DataFrame(data), sheet
    except:
        return pd.DataFrame(), None

def sync_to_sheet(df, sheet_obj):
    if sheet_obj is not None:
        sheet_obj.clear()
        sheet_obj.update([df.columns.values.tolist()] + df.fillna("").values.tolist())

def add_time(start_time_str, hours, minutes):
    try:
        t = datetime.strptime(start_time_str, "%H:%M")
        return (t + timedelta(hours=hours, minutes=minutes)).strftime("%H:%M")
    except:
        return ""
