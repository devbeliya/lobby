from datetime import datetime

def safe_parse_date(date_str, format="%Y-%m-%d"):
    try:
        return datetime.strptime(date_str, format)
    except ValueError:
        return None

def format_date(dt_obj, format="%d-%m-%Y %H:%M"):
    if dt_obj:
        return dt_obj.strftime(format)
    return ""
