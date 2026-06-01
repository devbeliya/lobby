import os
import json
import gspread
from datetime import datetime
from oauth2client.service_account import ServiceAccountCredentials
from flask import session
import config

gspread_client = None
spreadsheet_instance = None

def get_sheet(sheet_name):
    global gspread_client, spreadsheet_instance
    if gspread_client is None or spreadsheet_instance is None:
        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        creds = ServiceAccountCredentials.from_json_keyfile_name(config.JSON_PATH, scope)
        gspread_client = gspread.authorize(creds)
        spreadsheet_instance = gspread_client.open_by_key(config.SPREADSHEET_ID)
    return spreadsheet_instance.worksheet(sheet_name)

def refresh_local_backup():
    try:
        crew_sheet = get_sheet("Crew_Data")
        crew_raw = crew_sheet.get_all_values()
        crew_cols = crew_raw[0] if crew_raw else []
        crew_data = crew_raw[1:] if crew_raw else []

        train_sheet = get_sheet("Train_Master")
        train_raw = train_sheet.get_all_values()
        train_cols = train_raw[0] if train_raw else []
        train_data = train_raw[1:] if train_raw else []

        try:
            leave_sheet = get_sheet("Leave_Data")
            leave_raw = leave_sheet.get_all_values()
            leave_cols = leave_raw[0] if leave_raw else ["Crew Name", "Leave Type", "Start Date", "End Date"]
            leave_data = leave_raw[1:] if leave_raw else []
        except:
            leave_cols = ["Crew Name", "Leave Type", "Start Date", "End Date"]
            leave_data = []

        backup_content = {
            "crew_cols": crew_cols, "crew_data": crew_data,
            "train_cols": train_cols, "train_data": train_data,
            "leave_cols": leave_cols, "leave_data": leave_data
        }

        with open(config.BACKUP_FILE, "w", encoding="utf-8") as f:
            json.dump(backup_content, f, ensure_ascii=False, indent=4)
        return backup_content
    except Exception as e:
        return {"crew_cols": [], "crew_data": [], "train_cols": [], "train_data": [], "leave_cols": [], "leave_data": []}

def read_backup():
    if not os.path.exists(config.BACKUP_FILE):
        return refresh_local_backup()
    try:
        with open(config.BACKUP_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return refresh_local_backup()

def read_drafts():
    if os.path.exists(config.DRAFT_FILE):
        try:
            with open(config.DRAFT_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return []
    return []

def write_drafts(data):
    with open(config.DRAFT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def add_to_draft(action_type, crew_name, payload):
    drafts = read_drafts()
    drafts.append({
        "timestamp": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
        "type": action_type,
        "crew_name": crew_name,
        "payload": payload
    })
    write_drafts(drafts)

def add_to_sim(action_type, crew_name, payload):
    if "sim_drafts" not in session:
        session["sim_drafts"] = []
    session["sim_drafts"].append({
        "timestamp": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
        "type": action_type,
        "crew_name": crew_name,
        "payload": payload
    })
    session.modified = True
