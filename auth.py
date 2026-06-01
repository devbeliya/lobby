import os
import json
from flask import Blueprint, request, session, redirect, url_for
import config

auth_bp = Blueprint('auth', __name__)

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "").strip()

        correct_id = "dev"
        correct_pw = "1992"

        if os.path.exists(config.AUTH_FILE):
            try:
                with open(config.AUTH_FILE, "r", encoding="utf-8") as f:
                    creds = json.load(f)
                    correct_id = str(creds.get("admin_id", "dev")).strip().lower()
                    correct_pw = str(creds.get("admin_pw", "1992")).strip()
            except:
                pass

        if username == correct_id and password == correct_pw:
            session["is_admin"] = True
            return redirect(url_for("actions.home"))
        else:
            return '''
            <div style="text-align:center; margin-top:50px; font-family: Arial, sans-serif;">
                <h3 style="color:red;">❌ गलत यूजर आईडी या पासवर्ड!</h3>
                <a href="/login" style="padding:10px 20px; background-color:#1a237e; color:white; text-decoration:none; border-radius:5px;">दोबारा कोशिश करें</a>
            </div>
            '''
    return '''
    <html lang="hi">
    <head><meta charset="UTF-8"><title>नैनपुर लॉबी - लॉगिन</title></head>
    <body style="font-family: Arial, sans-serif; background-color: #eef2f3; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0;">
        <div style="background: white; padding: 30px; border-radius: 8px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); text-align: center; width: 320px;">
            <h2 style="color: #1a237e; margin-bottom: 20px;">🚂 नैनपुर लॉबी एडमिन लॉगिन</h2>
            <form method="post">
                <div style="margin-bottom: 15px; text-align: left;">
                    <label style="font-weight: bold; color: #555;">यूजर आईडी (User ID):</label>
                    <input type="text" name="username" placeholder="जैसे: dev" required style="width: 100%; padding: 10px; border: 1px solid #ccc; border-radius: 4px; margin-top:5px; box-sizing: border-box;">
                </div>
                <div style="margin-bottom: 20px; text-align: left;">
                    <label style="font-weight: bold; color: #555;">पासवर्ड (Password):</label>
                    <input type="password" name="password" placeholder="जैसे: 1992" required style="width: 100%; padding: 10px; border: 1px solid #ccc; border-radius: 4px; margin-top:5px; box-sizing: border-box;">
                </div>
                <button type="submit" style="width: 100%; padding: 12px; background-color: #1a237e; color: white; border: none; border-radius: 4px; font-weight: bold; cursor: pointer;">लॉगिन करें</button>
            </form>
        </div>
    </body>
    </html>
    '''

@auth_bp.route("/logout")
def logout():
    session.pop("is_admin", None)
    return redirect(url_for("actions.home"))
