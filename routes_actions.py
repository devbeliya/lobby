from flask import Blueprint, request, session, render_template_string
from datetime import datetime, timedelta
from collections import defaultdict
import os
import config
import database
import templates

actions_bp = Blueprint('actions', __name__)

@actions_bp.route("/")
def home():
    try:
        backup = database.read_backup()

        crew_cols = backup.get("crew_cols", [])
        crew_data = backup.get("crew_data", [])
        crew_list = [r[0] for r in crew_data] if crew_data else []

        train_data = backup.get("train_data", [])
        trains = [r[0] for r in train_data] if train_data else []

        leave_cols = backup.get("leave_cols", ["Crew Name", "Leave Type", "Start Date", "End Date"])
        leave_data = backup.get("leave_data", [])

        is_admin_mode = bool(session.get("is_admin"))
        if is_admin_mode:
            draft_data = database.read_drafts()
        else:
            draft_data = session.get("sim_drafts", [])

        return render_template_string(
            templates.HTML_DASHBOARD,
            crew_data=crew_data, crew_cols=crew_cols, crew_list=crew_list,
            trains=trains, draft_data=draft_data, leave_data=leave_data,
            leave_cols=leave_cols, is_admin=is_admin_mode
        )
    except Exception as e:
        return f"<h1>⚠️ System Error:</h1><h2 style='color:red;'>{str(e)}</h2>"

@actions_bp.route("/pull_from_sheets", methods=["POST"])
def pull_from_sheets():
    if not session.get("is_admin"):
        return "Unauthorized!", 403
    database.refresh_local_backup()
    return "OK"

@actions_bp.route("/log_duty", methods=["POST"])
def log_duty():
    name = request.form.get("crew_name")
    train = request.form.get("train_no")
    dep_date_str = request.form.get("dep_date")
    rest_type = request.form.get("rest_type")

    try:
        dep_dt = datetime.strptime(dep_date_str, "%Y-%m-%d")
        backup = database.read_backup()
        train_cols = backup.get("train_cols", [])
        train_data = backup.get("train_data", [])
        train_records = [dict(zip(train_cols, r)) for r in train_data]

        days_to_add = 0
        arr_time_str = "12:00"

        for t in train_records:
            if str(t.get('Train No', t.get('Train no', ''))).strip() == str(train).strip():
                try:
                    days_to_add = int(t.get('Day Offset', 0))
                    arr_time_str = str(t.get('Arr Time', '12:00')).strip()
                except: pass
                break

        arr_date = dep_dt + timedelta(days=days_to_add)
        try: arr_time_obj = datetime.strptime(arr_time_str, "%H:%M").time()
        except: arr_time_obj = datetime.strptime("12:00", "%H:%M").time()

        arr_dt = datetime.combine(arr_date, arr_time_obj)
        arr_str_to_save = arr_dt.strftime("%d-%m-%Y %H:%M")

        if rest_type == "PR":
            rest_val = "30:30"
            avail_dt = arr_dt + timedelta(hours=30, minutes=30)
        else:
            rest_val = "16:30"
            avail_dt = arr_dt + timedelta(hours=16, minutes=30)

        payload = {"train": train, "arr_time": arr_str_to_save, "rest_val": rest_val, "avail_time": avail_dt.strftime("%d-%m-%Y %H:%M")}

        if session.get("is_admin"): database.add_to_draft("log_duty", name, payload)
        else: database.add_to_sim("log_duty", name, payload)
        return "OK"
    except Exception as e: return str(e)

@actions_bp.route("/add_leave", methods=["POST"])
def add_leave():
    name = request.form.get("crew_name")
    payload = {"leave_type": request.form.get("leave_type"), "start": request.form.get("start"), "end": request.form.get("end")}
    if session.get("is_admin"): database.add_to_draft("add_leave", name, payload)
    else: database.add_to_sim("add_leave", name, payload)
    return "OK"

@actions_bp.route("/update_pr", methods=["POST"])
def update_pr():
    name = request.form.get("crew_name")
    date_str = request.form.get("pr_date")
    try: formatted_date = datetime.strptime(date_str, "%Y-%m-%d").strftime("%d-%m-%Y")
    except: formatted_date = date_str
    payload = {"formatted_date": formatted_date}
    if session.get("is_admin"): database.add_to_draft("update_pr", name, payload)
    else: database.add_to_sim("update_pr", name, payload)
    return "OK"

@actions_bp.route("/update_status", methods=["POST"])
def update_status():
    name = request.form.get("crew_name")
    payload = {"new_status": request.form.get("new_status"), "new_avail": request.form.get("new_avail")}
    if session.get("is_admin"): database.add_to_draft("update_status", name, payload)
    else: database.add_to_sim("update_status", name, payload)
    return "OK"

@actions_bp.route("/sync_to_sheets", methods=["POST"])
def sync_to_sheets():
    if not session.get("is_admin"): return "Unauthorized!", 403
    drafts = database.read_drafts()
    if not drafts: return "No local changes to sync."

    try:
        crew_sheet = database.get_sheet("Crew_Data")
        leave_sheet = database.get_sheet("Leave_Data")
        crew_names = crew_sheet.col_values(1)
        crew_updates = defaultdict(list)
        leave_rows_to_append = []

        for item in drafts:
            action, name, p = item["type"], item["crew_name"], item["payload"]
            if name in crew_names:
                row_idx = crew_names.index(name) + 1
                if action == "log_duty":
                    crew_updates[row_idx].extend([{'range': f'C{row_idx}:F{row_idx}', 'values': [[p["train"], p["arr_time"], p["rest_val"], p["avail_time"]]]}, {'range': f'I{row_idx}', 'values': [['HQ']]}])
                elif action == "update_pr":
                    crew_updates[row_idx].append({'range': f'G{row_idx}', 'values': [[p["formatted_date"]]]})
                elif action == "update_status":
                    if p["new_status"]: crew_updates[row_idx].append({'range': f'I{row_idx}', 'values': [[p["new_status"]]]})
                    if p["new_avail"]: crew_updates[row_idx].append({'range': f'F{row_idx}', 'values': [[p["new_avail"]]]})
            if action == "add_leave": leave_rows_to_append.append([name, p["leave_type"], p["start"], p["end"]])

        flat_crew_updates = [u for r in crew_updates.values() for u in r]
        if flat_crew_updates: crew_sheet.batch_update(flat_crew_updates)
        if leave_rows_to_append: leave_sheet.append_rows(leave_rows_to_append)

        if os.path.exists(config.DRAFT_FILE): os.remove(config.DRAFT_FILE)
        database.refresh_local_backup()
        return "OK"
    except Exception as e: return f"Sync failed: {str(e)}"

@actions_bp.route("/clear_drafts", methods=["POST"])
def clear_drafts():
    if not session.get("is_admin"): return "Unauthorized!", 403
    if os.path.exists(config.DRAFT_FILE): os.remove(config.DRAFT_FILE)
    return "OK"

@actions_bp.route("/clear_sim", methods=["POST"])
def clear_sim():
    session.pop("sim_drafts", None)
    return "OK"
