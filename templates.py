# ==========================================
# templates.py
# ==========================================

HTML_DASHBOARD = """<!DOCTYPE html>
<html lang="hi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0"> 
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; padding: 15px; background: #eef2f3; margin: 0; }
        .card { margin-bottom: 20px; padding: 15px; background: white; border-radius: 10px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); overflow-x: auto; }
        
        /* टेबल की स्टाइलिंग */
        table { width: 100%; border-collapse: collapse; font-size: 13px; min-width: 600px; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: center; white-space: nowrap; }
        th { background: #1a237e; color: white; }
        
        /* इनपुट और बटन की स्टाइलिंग */
        select, input { padding: 10px; width: 100%; margin: 8px 0 15px 0; border: 1px solid #ccc; border-radius: 5px; box-sizing: border-box; font-size: 14px;}
        label { font-weight: bold; color: #333; font-size: 14px; display: block; margin-top: 5px; }
        button { padding: 12px; background: #d84315; color: white; border: none; border-radius: 5px; cursor: pointer; font-weight: bold; width: 100%; margin-top: 10px; font-size: 15px;}
        .roster-btn { background: #d84315; width: 100%; font-size: 16px; margin-top: 10px;}
        
        .flex-row { display: flex; gap: 10px; flex-wrap: wrap; }
        .flex-col { flex: 1; min-width: 250px; }
        
        .draft-badge { background: #e65100; color: white; padding: 2px 6px; border-radius: 4px; font-size: 11px; font-weight: bold; }
        .sim-badge { background: #0288d1; color: white; padding: 2px 6px; border-radius: 4px; font-size: 11px; font-weight: bold; }
        
        /* मोबाइल फोन के लिए खास डिज़ाइन (Responsive) */
        @media (max-width: 768px) {
            body { padding: 10px; }
            .card { padding: 10px; }
            h2 { font-size: 18px !important; }
            h3 { font-size: 16px; }
            th, td { padding: 6px; font-size: 12px; }
            .flex-row { flex-direction: column; }
            .flex-col { width: 100%; }
        }
    </style>
    <script>
        async function handleFormSubmit(event, form) {
            event.preventDefault();
            const formData = new FormData(form);
            const response = await fetch(form.action, { method: 'POST', body: formData });
            const resultText = await response.text();
            if(resultText === "OK") {
                alert("✅ Action Registered Successfully!");
                location.reload();
            } else {
                alert("❌ Error: " + resultText);
            }
        }

        // ड्रॉपडाउन से फॉर्म बदलने का फंक्शन
        function showSelectedForm() {
            // पहले सारे फॉर्म्स छिपाएं
            document.getElementById('form_log_duty').style.display = 'none';
            document.getElementById('form_add_leave').style.display = 'none';
            document.getElementById('form_update_pr').style.display = 'none';
            document.getElementById('form_update_status').style.display = 'none';

            // जो सेलेक्ट किया है उसे दिखाएं
            let selected = document.getElementById('actionSelector').value;
            if(selected) {
                document.getElementById(selected).style.display = 'block';
            }
        }
        
        // पेज लोड होते ही सही फॉर्म सेट करें
        window.onload = function() {
            showSelectedForm();
        };
    </script>
</head>
<body>
    <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; background: #1a237e; color: white; padding: 15px; border-radius: 8px; margin-bottom: 20px; gap: 10px;">
        <div>
            <h2 style="margin: 0; font-size: 22px;">🚂 Nainpur Lobby - Master Control</h2>
            <p style="margin: 5px 0 0 0; font-size: 12px; color: #cbd5e1;">दक्षिण पूर्व मध्य रेलवे - सुपरफास्ट लोकल डेटा मोड</p>
        </div>
        <div style="display: flex; gap: 10px; flex-wrap: wrap; align-items: center;">
            {% if is_admin %}
                <span style="background: #4caf50; padding: 6px 12px; border-radius: 4px; font-weight: bold; font-size: 13px;">🔓 Admin Mode</span>
                <a href="/logout" style="color: white; text-decoration: none; font-weight: bold; border: 1px solid white; padding: 5px 10px; border-radius: 4px;">Logout</a>
            {% else %}
                <span style="background: #0288d1; padding: 6px 12px; border-radius: 4px; font-weight: bold; font-size: 13px;">🔬 Simulator Mode</span>
                <a href="/login" style="color: white; text-decoration: none; font-weight: bold; border: 1px solid white; padding: 5px 10px; border-radius: 4px;">Admin Login</a>
            {% endif %}
        </div>
    </div>

    <!-- ड्राफ्ट और सिमुलेटर सेक्शन -->
    <div class="card" style="border-left: 5px solid #2e7d32; background: #f1f8e9;">
        <h3 style="color: #2e7d32; margin-top: 0;">
            {% if is_admin %}📋 Pending Local Changes (Draft Mode){% else %}🔬 Active Sandbox Simulations{% endif %}
        </h3>
        {% if draft_data %}
        <div style="overflow-x: auto;">
            <table style="background: white; margin-bottom: 15px;">
                <tr>
                    <th>Time Stamp</th>
                    <th>Action</th>
                    <th>Crew Name</th>
                    <th>Details</th>
                </tr>
                {% for d in draft_data %}
                <tr>
                    <td>{{ d.timestamp }}</td>
                    <td>
                        <span class="{% if is_admin %}draft-badge{% else %}sim-badge{% endif %}">
                            {{ d.type.upper() }} {% if not is_admin %}(TEMP){% endif %}
                        </span>
                    </td>
                    <td><b>{{ d.crew_name }}</b></td>
                    <td style="text-align: left; padding-left: 10px;">
                        {% if d.type == 'log_duty' %}
                            Train: <b>{{ d.payload.train }}</b> | Arr: {{ d.payload.arr_time }} | Avail: {{ d.payload.avail_time }}
                        {% elif d.type == 'update_pr' %}
                            New PR: {{ d.payload.formatted_date }}
                        {% elif d.type == 'update_status' %}
                            {% if d.payload.new_status %}Status: {{ d.payload.new_status }} {% endif %}
                        {% elif d.type == 'add_leave' %}
                            Type: {{ d.payload.leave_type }} ({{ d.payload.start }} to {{ d.payload.end }})
                        {% endif %}
                    </td>
                </tr>
                {% endfor %}
            </table>
        </div>
        <div class="flex-row">
            {% if is_admin %}
                <form class="flex-col" action="/sync_to_sheets" method="POST" onsubmit="handleFormSubmit(event, this)">
                    <button type="submit" style="background: #2e7d32;">🚀 Sync All Changes</button>
                </form>
                <form class="flex-col" action="/pull_from_sheets" method="POST" onsubmit="handleFormSubmit(event, this)">
                    <button type="submit" style="background: #006064;">📥 Fetch Fresh Data</button>
                </form>
                <form class="flex-col" action="/clear_drafts" method="POST" onsubmit="handleFormSubmit(event, this)">
                    <button type="submit" style="background: #c62828;">🗑️ Clear Drafts</button>
                </form>
            {% else %}
                <form class="flex-col" action="/clear_sim" method="POST" onsubmit="handleFormSubmit(event, this)">
                    <button type="submit" style="background: #c62828;">🧹 Clear Simulator Data</button>
                </form>
            {% endif %}
        </div>
        {% else %}
            {% if is_admin %}
                <div style="display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;">
                    <p style="color: #555; font-style: italic; margin: 0;">No pending changes. Local data is clean!</p>
                    <form action="/pull_from_sheets" method="POST" onsubmit="handleFormSubmit(event, this)" style="margin: 0;">
                        <button type="submit" style="background: #006064; padding: 8px 15px; margin: 0;">📥 Fetch Fresh Data</button>
                    </form>
                </div>
            {% else %}
                <p style="color: #0288d1; font-style: italic; margin: 0;">ℹ️ सिमुलेटर खाली है। नीचे दिए गए फॉर्म्स से डेटा जोड़कर टेस्ट करें।</p>
            {% endif %}
        {% endif %}
    </div>

    <!-- 📄 रोस्टर जेनरेटर (वापस ऊपर सेट किया गया) -->
    <div class="card" style="border-left: 5px solid #d84315;">
        <h3 style="color: #d84315; margin-top: 0;">📄 Generate Smart Roster (FAFO Logic)</h3>
        <form action="/roster" method="POST" target="_blank">
            <div class="flex-row">
                <div class="flex-col">
                    <label>Start Date:</label>
                    <input type="date" name="start_date" required>
                </div>
                <div class="flex-col">
                    <label>Number of Days:</label>
                    <input type="number" name="days" value="1" min="1" required>
                </div>
            </div>
            <button type="submit" class="roster-btn">🖨️ Generate & Print Roster</button>
        </form>
    </div>

    <!-- 📊 लाइव स्टेटस (इसमें कॉलम 2, 8, और 9 को छिपाया गया है) -->
    <div class="card" style="border-left: 5px solid #1a237e;">
        <h3 style="color: #1a237e; margin-top: 0;">📊 Live Status (From Local Backup)</h3>
        <table>
            <tr>
                {% for col in crew_cols %}
                    {% if loop.index not in [2, 8, 9] %}
                        <th>{{ col }}</th>
                    {% endif %}
                {% endfor %}
            </tr>
            {% for row in crew_data %}
            <tr>
                {% for val in row %}
                    {% if loop.index not in [2, 8, 9] %}
                        <td>{{ val }}</td>
                    {% endif %}
                {% endfor %}
            </tr>
            {% endfor %}
        </table>
    </div>

    <!-- 🌴 छुट्टियों का टेबल -->
    <div class="card" style="border-left: 5px solid #006064;">
        <h3 style="color: #006064; margin-top: 0;">🌴 Crew Leave Records</h3>
        {% if leave_data %}
        <table>
            <tr>{% for col in leave_cols %}<th>{{ col }}</th>{% endfor %}</tr>
            {% for row in leave_data %}<tr>{% for val in row %}<td>{{ val }}</td>{% endfor %}</tr>{% endfor %}
        </table>
        {% else %}
        <p style="color: #555; font-style: italic;">No active leave records found.</p>
        {% endif %}
    </div>

    <!-- 📝 क्रू डेटा एंट्री / एक्शन पैनल (ड्रॉपडाउन लॉजिक के साथ) -->
    <div class="card" style="border-left: 5px solid #1a237e;">
        <h3 style="color: #1a237e; margin-top: 0;">📝 क्रू डेटा एंट्री / एक्शन पैनल</h3>
        <p style="font-size: 13px; color: #555; margin-top: -5px; margin-bottom: 15px;">
            ℹ️ नीचे लिस्ट से वह कार्य चुनें जिसे आप अभी करना चाहते हैं। केवल वही फॉर्म सामने आएगा।
        </p>

        <label style="font-size: 16px; color: black; margin-bottom: 8px;"><b>क्या कार्य करना है चुनें (Select Action):</b></label>
        <select id="actionSelector" onchange="showSelectedForm()" style="border: 2px solid #1a237e; font-weight: bold; background: #f8f9fa;">
            <option value="form_log_duty">🚂 1. ट्रेन प्रस्थान ड्यूटी लॉग करें (Log Crew Departure)</option>
            <option value="form_add_leave">🌴 2. Leave Management (छुट्टी जोड़ें)</option>
            <option value="form_update_pr">📅 3. PR Date Update (PR अपडेट करें)</option>
            <option value="form_update_status">⚙️ 4. Manual Status/Avail Update (मैनुअल स्टेटस)</option>
        </select>
        
        <hr style="border: 1px dashed #ccc; margin: 20px 0;">

        <!-- 1. ड्यूटी फॉर्म -->
        <div id="form_log_duty">
            <h4 style="margin-bottom: 10px; color: #d84315; margin-top: 0;">🚂 1. ट्रेन प्रस्थान ड्यूटी लॉग करें</h4>
            <form action="/log_duty" method="POST" onsubmit="handleFormSubmit(event, this)">
                <label>Crew Name:</label>
                <select name="crew_name" required>{% for name in crew_list %}<option value="{{name}}">{{name}}</option>{% endfor %}</select>
                
                <label>Train No:</label>
                <select name="train_no" required>
                    <option value="">Select Train...</option>
                    {% for t in trains %}<option value="{{t}}">{{t}}</option>{% endfor %}
                </select>
                
                <label>Departure Date:</label>
                <input type="date" name="dep_date" required>
                
                <label>Granted Rest (After Return):</label>
                <select name="rest_type" required>
                    <option value="NORMAL">Normal Rest (16:30 Hr)</option>
                    <option value="PR">PR Rest (30:30 Hr)</option>
                </select>
                <button type="submit" style="background: #e65100;">Add to Draft Queue</button>
            </form>
        </div>

        <!-- 2. छुट्टी फॉर्म -->
        <div id="form_add_leave" style="display: none;">
            <h4 style="margin-bottom: 10px; color: #e65100; margin-top: 0;">🌴 2. Leave Management</h4>
            <form action="/add_leave" method="POST" onsubmit="handleFormSubmit(event, this)">
                <label>Crew Name:</label>
                <select name="crew_name">{% for name in crew_list %}<option value="{{name}}">{{name}}</option>{% endfor %}</select>
                
                <label>Leave Type:</label>
                <input type="text" name="leave_type" placeholder="Leave Type (Sick/Privilege/CR)" required>
                
                <div class="flex-row">
                    <div class="flex-col">
                        <label>Start Date:</label>
                        <input type="date" name="start" required>
                    </div>
                    <div class="flex-col">
                        <label>End Date:</label>
                        <input type="date" name="end" required>
                    </div>
                </div>
                <button type="submit" style="background: #e65100;">Add Leave</button>
            </form>
        </div>

        <!-- 3. पीआर (PR) अपडेट फॉर्म -->
        <div id="form_update_pr" style="display: none;">
            <h4 style="margin-bottom: 10px; color: #8e24aa; margin-top: 0;">📅 3. PR Date Update</h4>
            <form action="/update_pr" method="POST" onsubmit="handleFormSubmit(event, this)">
                <label>Crew Name:</label>
                <select name="crew_name">{% for name in crew_list %}<option value="{{name}}">{{name}}</option>{% endfor %}</select>
                <label>Select PR Date:</label>
                <input type="date" name="pr_date" required>
                <button type="submit" style="background: #8e24aa;">Add PR to Draft</button>
            </form>
        </div>

        <!-- 4. मैन्युअल स्टेटस फॉर्म -->
        <div id="form_update_status" style="display: none;">
            <h4 style="margin-bottom: 10px; color: #00897b; margin-top: 0;">⚙️ 4. Manual Status/Avail Update</h4>
            <form action="/update_status" method="POST" onsubmit="handleFormSubmit(event, this)">
                <label>Crew Name:</label>
                <select name="crew_name">{% for name in crew_list %}<option value="{{name}}">{{name}}</option>{% endfor %}</select>
                <label>New Status:</label>
                <input type="text" name="new_status" placeholder="Status (e.g. HQ, On Run)">
                <label>New Avail Time:</label>
                <input type="text" name="new_avail" placeholder="Avail Time (DD-MM-YYYY HH:MM)">
                <button type="submit" style="background: #00897b;">Add Override to Draft</button>
            </form>
        </div>
    </div>

</body>
</html>"""

HTML_ROSTER = """<!DOCTYPE html>
<html lang="hi">
<head>
    <meta charset="UTF-8">
    <title>Nainpur Lobby Master Roster</title>
    <style>
        body { font-family: 'Segoe UI', Arial, sans-serif; margin: 20px; background: white; color: #333; }
        .header { text-align: center; margin-bottom: 10px; border-bottom: 2px solid #0b3b84; padding-bottom: 10px; }
        .header h2 { margin: 5px 0; color: #0b3b84; font-size: 20px; }
        .header p { margin: 2px 0; font-size: 12px; color: #555; }
        .date-header { background-color: #0b3b84; color: white; font-weight: bold; padding: 6px 10px; font-size: 13px; margin-top: 15px; border-radius: 3px 3px 0 0; }
        table { width: 100%; border-collapse: collapse; font-size: 11px; margin-bottom: 15px; }
        th, td { border: 1px solid #ddd; padding: 6px 4px; text-align: center; vertical-align: middle; }
        th { background-color: #f8f9fa; font-weight: bold; color: #333; }
        .row-normal { background-color: #ffffff; }
        .row-pr { background-color: #e1f5fe; }
        .row-na { background-color: #ffebee; color: #d32f2f; }
        .fafo-time { color: #2e7d32; font-size: 9px; display: block; margin-top: 2px; }
        .pr-badge { background-color: #1976d2; color: white; padding: 1px 4px; border-radius: 3px; font-size: 9px; margin-left: 4px; }
        .current-rest { color: #e65100; font-weight: bold; }
        .na-text { font-weight: bold; color: #d32f2f; }
        .print-btn { display: block; width: 150px; margin: 0 auto 20px auto; padding: 8px; background: #0b3b84; color: white; text-align: center; cursor: pointer; border: none; border-radius: 4px; }
        @media print { .print-btn { display: none; } body { margin: 0; } }
    </style>
</head>
<body>
    <button class="print-btn" onclick="window.print()">🖨️ Print Roster</button>
    <div class="header">
        <h2>South East Central Railway - Nainpur Lobby Roster</h2>
        <p>Roster Base Date: {{ current_date }}</p>
    </div>
    {% for date_key, data in grouped_roster.items() %}
    <div class="date-header">DATE: {{ date_key }}</div>
    <table>
        <tr>
            <th width="3%">S.No</th>
            <th width="8%">Train No</th>
            <th width="8%">Dep Time</th>
            <th width="25%">Crew (FAFO Order)</th>
            <th width="12%">Current Rest<br>(Dep - Arr)</th>
            <th width="12%">Granted Rest<br>(After Duty)</th>
            <th width="12%">Next Avail Time</th>
            <th width="10%">Last PR Date</th>
            <th width="10%">Next PR Due</th>
        </tr>
        {% for r in data.trips %}
        <tr class="{% if 'NA' in r.crew_name %}row-na{% elif 'PR' in r.granted_rest %}row-pr{% else %}row-normal{% endif %}">
            <td>{{ loop.index }}</td>
            <td><b>{{ r.train_no }}</b></td>
            <td>{{ r.dep_time }}</td>
            {% if 'NA' in r.crew_name %}
                <td colspan="6" class="na-text">⚠️ NA (Shortage)</td>
            {% else %}
                <td style="text-align: left; padding-left: 10px;">
                    <b>{{ r.crew_name }}</b> {% if 'PR' in r.granted_rest %}<span class="pr-badge">PR</span>{% endif %}
                    <span class="fafo-time">[FAFO Time: {{ r.avail_time }}]</span>
                </td>
                <td class="current-rest">{{ r.gap }}</td>
                <td>{{ r.granted_rest }}</td>
                <td>{{ r.next_avail }}</td>
                <td>{{ r.last_pr }}</td>
                <td>{{ r.next_pr_due }}</td>
            {% endif %}
        </tr>
        {% endfor %}
    </table>

    <div style="margin-bottom: 25px; padding: 12px; background: #f5f5f5; border: 1px solid #e0e0e0; border-radius: 6px;">
        <b style="color: #e65100; font-size: 12px;">😴 Available But Unutilized Crew on this Day:</b>
        <div style="margin-top: 5px;">
        {% if data.unutilized %}
            {% for c in data.unutilized %}
                <span style="display: inline-block; background: #e0f2f1; color: #004d40; padding: 4px 8px; margin: 3px; border-radius: 4px; font-size: 11px; border: 1px solid #b2dfdb;">
                    <b>{{ c.name }}</b> <span style="color: #555; font-size: 10px;">(Avail: {{ c.avail_time }})</span>
                </span>
            {% endfor %}
        {% else %}
            <span style="font-size: 11px; color: #757575; font-style: italic;">None (All available crew were utilized or no crew was free)</span>
        {% endif %}
        </div>
    </div>
    {% endfor %}
</body>
</html>"""
