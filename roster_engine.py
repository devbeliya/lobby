from flask import Blueprint, request, render_template_string, session
from datetime import datetime, timedelta
import database
import templates

roster_bp = Blueprint('roster', __name__)

@roster_bp.route("/roster", methods=["POST"])
def generate_roster():
    start_date_str = request.form.get("start_date")
    days = int(request.form.get("days", 1))
    start_date_dt = datetime.strptime(start_date_str, "%Y-%m-%d")

    backup = database.read_backup()

    crew_records = [dict(zip(backup["crew_cols"], r)) for r in backup["crew_data"]]
    train_data = [dict(zip(backup["train_cols"], r)) for r in backup["train_data"]]
    leave_records = [dict(zip(backup["leave_cols"], r)) for r in backup["leave_data"]]

    crew_data = {}
    for row in crew_records:
        name = str(row.get('Crew Name', '')).strip()
        pr_str = str(row.get('Last PR Date', '01-01-2000')).strip()
        avail_str = str(row.get('Avail Time', '01-01-2000 00:00')).strip()
        arr_str = str(row.get('Arrival Time', row.get('Arr Time', '01-01-2000 00:00'))).strip()
        rest_val_str = str(row.get('Granted Rest', row.get('Rest Val', '16:30'))).strip()

        try:
            last_pr_dt = datetime.strptime(f"{pr_str} 00:00", "%d-%m-%Y %H:%M")
        except:
            last_pr_dt = datetime.strptime("01-01-2000 00:00", "%d-%m-%Y %H:%M")

        try:
            avail_dt = datetime.strptime(avail_str, "%d-%m-%Y %H:%M")
        except:
            avail_dt = datetime.strptime("01-01-2000 00:00", "%d-%m-%Y %H:%M")

        try:
            last_arrival_dt = datetime.strptime(arr_str, "%d-%m-%Y %H:%M")
        except:
            last_arrival_dt = avail_dt - timedelta(hours=16, minutes=30)

        is_currently_pr = "30:30" in rest_val_str or "PR" in rest_val_str
        normal_avail_dt = last_arrival_dt + timedelta(hours=16, minutes=30) if is_currently_pr else avail_dt

        crew_data[name] = {
            "last_pr_time": last_pr_dt, "avail_time": avail_dt,
            "last_arrival_time": last_arrival_dt, "type": str(row.get('Type', 'LPP')).strip().upper(),
            "actual_pr_granted": is_currently_pr, "normal_avail_time": normal_avail_dt,
            "count_51703": 0  
        }

    if not session.get("is_admin") and "sim_drafts" in session:
        for item in session["sim_drafts"]:
            action = item["type"]
            c_name = item["crew_name"]
            p = item["payload"]

            if c_name in crew_data:
                if action == "log_duty":
                    try:
                        avail_dt = datetime.strptime(p["avail_time"], "%d-%m-%Y %H:%M")
                        arr_dt = datetime.strptime(p["arr_time"], "%d-%m-%Y %H:%M")
                        crew_data[c_name]["avail_time"] = avail_dt
                        crew_data[c_name]["last_arrival_time"] = arr_dt
                        is_currently_pr = "30:30" in p["rest_val"] or "PR" in p["rest_val"]
                        crew_data[c_name]["actual_pr_granted"] = is_currently_pr
                        crew_data[c_name]["normal_avail_time"] = arr_dt + timedelta(hours=16, minutes=30)
                    except: pass
                elif action == "update_pr":
                    try:
                        crew_data[c_name]["last_pr_time"] = datetime.strptime(f"{p['formatted_date']} 00:00", "%d-%m-%Y %H:%M")
                    except: pass
                elif action == "update_status":
                    if p["new_avail"]:
                        try: crew_data[c_name]["avail_time"] = datetime.strptime(p["new_avail"], "%d-%m-%Y %H:%M")
                        except: pass
            if action == "add_leave":
                leave_records.append({
                    "Crew Name": c_name, "Leave Type": p["leave_type"], "Start Date": p["start"], "End Date": p["end"]
                })

    grouped_roster = {}

    for day_offset in range(days):
        current_day = start_date_dt + timedelta(days=day_offset)
        date_key = current_day.strftime('%d-%m-%Y (%A)')
        utilized_today = set()
        grouped_roster[date_key] = {"trips": [], "unutilized": []}

        daily_trains = []
        for t in train_data:
            try:
                dep_time_str = str(t.get('Time', t.get('Dep Time', '00:00'))).strip() or '00:00'
                dep_h, dep_m = map(int, dep_time_str.split(':'))
                arr_time_str = str(t.get('Arr Time', '00:00')).strip() or '00:00'
                arr_h, arr_m = map(int, arr_time_str.split(':'))

                dep_datetime = current_day.replace(hour=dep_h, minute=dep_m)
                offset = int(t.get('Day Offset', 0))
                arr_datetime = current_day + timedelta(days=offset)
                arr_datetime = arr_datetime.replace(hour=arr_h, minute=arr_m)

                t_no = str(t.get('Train No', t.get('Train no', ''))).strip()
                daily_trains.append({
                    "Train No": t_no, "Dep_DT": dep_datetime, "Arr_DT": arr_datetime, "Type": str(t.get('Train Type', '')).strip().upper()
                })
            except: pass

        daily_trains.sort(key=lambda x: x["Dep_DT"])

        for train in daily_trains:
            dep_datetime = train["Dep_DT"]
            arr_datetime = train["Arr_DT"]
            train_no = train["Train No"]
            t_req = train["Type"]

            eligible_primary, eligible_pr_recall = [], []

            for name, data in crew_data.items():
                is_on_leave = False
                for l in leave_records:
                    if str(l.get('Crew Name', '')).strip().lower() == name.lower():
                        try:
                            s_str = str(l.get('Start Date', '')).strip().replace('/', '-')
                            e_str = str(l.get('End Date', '')).strip().replace('/', '-')
                            try:
                                l_start = datetime.strptime(s_str, "%Y-%m-%d").date()
                                l_end = datetime.strptime(e_str, "%Y-%m-%d").date()
                            except:
                                l_start = datetime.strptime(s_str, "%d-%m-%Y").date()
                                l_end = datetime.strptime(e_str, "%d-%m-%Y").date()

                            if (l_start <= dep_datetime.date() <= l_end) or (l_start <= arr_datetime.date() <= l_end):
                                is_on_leave = True
                                break
                        except: pass

                if not is_on_leave:
                    if data["avail_time"] <= dep_datetime:
                        eligible_primary.append((name, data, False))
                    elif data.get("actual_pr_granted", False) and data.get("normal_avail_time", data["avail_time"]) <= dep_datetime:
                        eligible_pr_recall.append((name, data, True))

            eligible_primary.sort(key=lambda x: x[1]["avail_time"])
            selected_name, selected_data, is_recalled = None, None, False
            t_req_safe = str(t_req).strip().upper()

            # --- SMART EXACT SHORTAGE PREDICTION ---
            target_limit = dep_datetime + timedelta(hours=24)
            upcoming_memu_trains = []
            for d_offset in range(3):
                chk_date = current_day + timedelta(days=d_offset)
                for tm in train_data:
                    if str(tm.get('Train Type', '')).strip().upper() == "MEMU":
                        try:
                            dh, dm = map(int, (str(tm.get('Time', tm.get('Dep Time', '00:00'))).strip() or '00:00').split(':'))
                            tm_dt = chk_date.replace(hour=dh, minute=dm)
                            if dep_datetime < tm_dt <= target_limit:
                                upcoming_memu_trains.append(tm_dt)
                        except: pass
            upcoming_memu_trains.sort()

            # यह फंक्शन चेक करता है कि क्या MEMU ड्राइवर को नॉर्मल ट्रेन में भेजना सेफ है
            def is_safe_to_send_memu():
                for i, m_dt in enumerate(upcoming_memu_trains):
                    drivers_avail_by_mdt = 0
                    for c_name, c_data in crew_data.items():
                        if str(c_data.get("type", "")).strip().upper() == "MEMU":
                            is_on_leave_mdt = False
                            for l in leave_records:
                                if str(l.get('Crew Name', '')).strip().lower() == c_name.lower():
                                    try:
                                        s_str = str(l.get('Start Date', '')).strip().replace('/', '-')
                                        e_str = str(l.get('End Date', '')).strip().replace('/', '-')
                                        l_start = datetime.strptime(s_str, "%Y-%m-%d" if "-" in s_str else "%d-%m-%Y").date()
                                        l_end = datetime.strptime(e_str, "%Y-%m-%d" if "-" in e_str else "%d-%m-%Y").date()
                                        if l_start <= m_dt.date() <= l_end:
                                            is_on_leave_mdt = True
                                            break
                                    except: pass
                            if not is_on_leave_mdt and c_data["avail_time"] <= m_dt:
                                drivers_avail_by_mdt += 1
                    
                    # अगर इस ड्राइवर को भेजने के बाद भी हमारे पास पर्याप्त MEMU ड्राइवर बचते हैं
                    if (drivers_avail_by_mdt - 1) < (i + 1):
                        return False
                return True

            is_memu_safe = is_safe_to_send_memu()

            for name, data, recalled_flag in eligible_primary:
                # --- MAX 3 DUTY RULE FOR 51703 ---
                if train_no == "51703" and data.get("count_51703", 0) >= 2:
                    continue  

                c_qual = str(data.get("type", "")).strip().upper()
                
                if t_req_safe == "MEMU":
                    if c_qual == "MEMU":
                        selected_name, selected_data, is_recalled = name, data, recalled_flag
                        break
                else:
                    if c_qual != "MEMU":
                        selected_name, selected_data, is_recalled = name, data, recalled_flag
                        break
                    else:
                        if is_memu_safe:
                            selected_name, selected_data, is_recalled = name, data, recalled_flag
                            break
                        else:
                            continue

            if not selected_name and t_req_safe != "MEMU":
                for name, data, recalled_flag in eligible_primary:
                    if train_no == "51703" and data.get("count_51703", 0) >= 2:
                        continue

                    c_qual = str(data.get("type", "")).strip().upper()
                    if c_qual == "MEMU" and is_memu_safe:
                        selected_name, selected_data, is_recalled = name, data, recalled_flag
                        break

            # --- PR Recall ---
            if not selected_name and eligible_pr_recall:
                eligible_pr_recall.sort(key=lambda x: x[1]["normal_avail_time"])
                
                for name, data, recalled_flag in eligible_pr_recall:
                    if train_no == "51703" and data.get("count_51703", 0) >= 2:
                        continue

                    c_qual = str(data.get("type", "")).strip().upper()
                    if t_req_safe == "MEMU":
                        if c_qual == "MEMU":
                            selected_name, selected_data, is_recalled = name, data, recalled_flag
                            break
                    else:
                        if c_qual != "MEMU":
                            selected_name, selected_data, is_recalled = name, data, recalled_flag
                            break
                        else:
                            if is_memu_safe:
                                selected_name, selected_data, is_recalled = name, data, recalled_flag
                                break
                            else:
                                continue

            if selected_name:
                if train_no == "51703":
                    selected_data["count_51703"] = selected_data.get("count_51703", 0) + 1
                else:
                    selected_data["count_51703"] = 0  
                
                if is_recalled:
                    selected_data["last_pr_time"] = selected_data.get("backup_last_pr_time", selected_data["last_pr_time"])
                
                time_since_pr = dep_datetime - selected_data["last_pr_time"]
                selected_data["backup_last_pr_time"] = selected_data["last_pr_time"]
                normal_next_avail = arr_datetime + timedelta(hours=16, minutes=30)
                
                gap_hours = (dep_datetime - selected_data["last_arrival_time"]).total_seconds() / 3600
                auto_pr_alert = ""
                
                # --- 1. SMART AUTO-PR UPDATE (5 Days = 120 Hours) ---
                if gap_hours >= 30.0 and time_since_pr.total_seconds() >= (5 * 24 * 3600):
                    selected_data["last_pr_time"] = dep_datetime
                    time_since_pr = timedelta(seconds=0) # PR हो गया, इसलिए काउंटर रीसेट
                    auto_pr_alert = " ✨ (Auto-PR Updated)"

                # --- 2. GRANTED REST PR CHECK (7 Days = 168 Hours) ---
                if time_since_pr.total_seconds() >= (7 * 24 * 3600):
                    granted_rest_str = "30:30 Hr (PR)"
                    next_avail = arr_datetime + timedelta(hours=30, minutes=30)
                    selected_data["last_pr_time"] = dep_datetime
                    selected_data["actual_pr_granted"] = True
                else:
                    granted_rest_str = "16:30 Hr"
                    next_avail = normal_next_avail
                    selected_data["actual_pr_granted"] = False

                display_name = f"{selected_name} ({selected_data['type']}){auto_pr_alert}"
                if is_recalled: display_name += " ⚠️ (PR-Recalled)"

                grouped_roster[date_key]["trips"].append({
                    'train_no': train_no, 'dep_time': dep_datetime.strftime('%H:%M'),
                    'crew_name': display_name, 'avail_time': selected_data["avail_time"].strftime('%d-%m %H:%M'),
                    'gap': f"{int(gap_hours)} Hr", 'granted_rest': granted_rest_str,
                    'next_avail': next_avail.strftime('%d-%m %H:%M'),
                    'last_pr': selected_data["last_pr_time"].strftime('%d-%m-%Y'),
                    'next_pr_due': (selected_data["last_pr_time"] + timedelta(days=7)).strftime('%d-%m-%Y')
                })

                selected_data["avail_time"] = next_avail
                selected_data["normal_avail_time"] = normal_next_avail
                selected_data["last_arrival_time"] = arr_datetime
                utilized_today.add(selected_name)
            else:
                grouped_roster[date_key]["trips"].append({
                    'train_no': train_no, 'dep_time': dep_datetime.strftime('%H:%M'),
                    'crew_name': '⚠️ NA (Shortage)', 'avail_time': '-', 'gap': '-', 'granted_rest': '-',
                    'next_avail': '-', 'last_pr': '-', 'next_pr_due': '-'
                })

        unutilized_crew = []
        end_of_day = current_day.replace(hour=23, minute=59, second=59)
        for name, data in crew_data.items():
            if name not in utilized_today:
                is_on_leave = False
                for l in leave_records:
                    if str(l.get('Crew Name', '')).strip().lower() == name.lower():
                        try:
                            s_str = str(l.get('Start Date', '')).strip().replace('/', '-')
                            e_str = str(l.get('End Date', '')).strip().replace('/', '-')
                            l_start = datetime.strptime(s_str, "%Y-%m-%d" if "-" in s_str else "%d-%m-%Y").date()
                            l_end = datetime.strptime(e_str, "%Y-%m-%d" if "-" in e_str else "%d-%m-%Y").date()
                            if l_start <= current_day.date() <= l_end:
                                is_on_leave = True
                                break
                        except: pass
                if data["avail_time"] <= end_of_day and not is_on_leave:
                    unutilized_crew.append({"name": f"{name} ({data['type']})", "avail_time": data["avail_time"].strftime('%d-%m %H:%M')})
        grouped_roster[date_key]["unutilized"] = unutilized_crew

    return render_template_string(templates.HTML_ROSTER, grouped_roster=grouped_roster, current_date=datetime.now().strftime("%d-%m-%Y"))
