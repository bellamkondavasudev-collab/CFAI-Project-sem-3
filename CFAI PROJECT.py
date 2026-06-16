from flask import Flask, request, redirect, url_for, session, jsonify, render_template_string

app = Flask(__name__)
app.secret_key = "smartparking123"

# Demo login credentials
USERNAME = "admin"
PASSWORD = "admin123"

parking_slots = [
    {"id": "A1", "status": "free"},
    {"id": "A2", "status": "free"},
    {"id": "A3", "status": "occupied"},
    {"id": "A4", "status": "free"},
    {"id": "B1", "status": "free"},
    {"id": "B2", "status": "occupied"}
]

LOGIN_PAGE = """
<!DOCTYPE html>
<html>
<head>
<title>Smart Parking Login</title>
<style>
body{
    font-family:Arial;
    background:linear-gradient(135deg,#1e3c72,#2a5298);
    display:flex;
    justify-content:center;
    align-items:center;
    height:100vh;
}
.card{
    background:white;
    padding:30px;
    border-radius:15px;
    width:350px;
    box-shadow:0 0 20px rgba(0,0,0,0.3);
}
h2{text-align:center;}
input{
    width:100%;
    padding:12px;
    margin:10px 0;
    border:1px solid #ccc;
    border-radius:6px;
}
button{
    width:100%;
    padding:12px;
    background:#2a5298;
    color:white;
    border:none;
    border-radius:6px;
    cursor:pointer;
}
.error{
    color:red;
    text-align:center;
}
</style>
</head>
<body>

<div class="card">
<h2>🚗 Smart Parking Login</h2>

{% if error %}
<p class="error">{{ error }}</p>
{% endif %}

<form method="POST">
<input type="text" name="username" placeholder="Username" required>
<input type="password" name="password" placeholder="Password" required>
<button type="submit">Login</button>
</form>

<p style="text-align:center;">
Demo Login<br>
admin / admin123
</p>
</div>

</body>
</html>
"""

DASHBOARD = """
<!DOCTYPE html>
<html>
<head>
<title>Smart Parking Dashboard</title>

<style>
body{
    margin:0;
    font-family:Arial;
    background:#f4f6f9;
}

.header{
    background:#1f2937;
    color:white;
    padding:20px;
    display:flex;
    justify-content:space-between;
}

.container{
    padding:20px;
}

.stats{
    background:white;
    padding:20px;
    border-radius:10px;
    margin-bottom:20px;
}

.btn{
    background:#16a34a;
    color:white;
    border:none;
    padding:10px 20px;
    border-radius:6px;
    cursor:pointer;
}

.logout{
    color:white;
    text-decoration:none;
}

.grid{
    display:grid;
    grid-template-columns:repeat(auto-fit,minmax(120px,1fr));
    gap:15px;
}

.slot{
    text-align:center;
    padding:20px;
    border-radius:10px;
    color:white;
    font-weight:bold;
}

.free{
    background:#22c55e;
}

.occupied{
    background:#ef4444;
}

.result{
    font-size:20px;
    margin:15px 0;
}

input{
    padding:10px;
}
</style>

</head>

<body>

<div class="header">
<h2>🚗 Smart Parking Allocation System</h2>
<a class="logout" href="/logout">Logout</a>
</div>

<div class="container">

<div class="stats">
<h3>Available Slots: <span id="count">0</span></h3>

<button class="btn" onclick="allocateSlot()">
Allocate Slot
</button>

<div class="result" id="result"></div>
</div>

<h3>Parking Layout</h3>
<div class="grid" id="slots"></div>

<br>

<h3>Release Slot</h3>

<input id="releaseId" placeholder="Enter Slot ID">
<button class="btn" onclick="releaseSlot()">Release</button>

</div>

<script>

async function loadSlots(){

    let response = await fetch('/slots');
    let data = await response.json();

    let html = '';
    let free = 0;

    data.forEach(slot=>{

        if(slot.status==='free') free++;

        html += `
        <div class="slot ${slot.status}">
            ${slot.id}<br><br>
            ${slot.status.toUpperCase()}
        </div>
        `;
    });

    document.getElementById('slots').innerHTML = html;
    document.getElementById('count').innerText = free;
}

async function allocateSlot(){

    let response = await fetch('/allocate',{
        method:'POST'
    });

    let data = await response.json();

    document.getElementById('result').innerHTML =
    data.message;

    loadSlots();
}

async function releaseSlot(){

    let id = document.getElementById('releaseId').value;

    let response = await fetch('/release/'+id,{
        method:'POST'
    });

    let data = await response.json();

    alert(data.message);

    loadSlots();
}

loadSlots();

</script>

</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == USERNAME and password == PASSWORD:
            session["user"] = username
            return redirect("/dashboard")

        return render_template_string(
            LOGIN_PAGE,
            error="Invalid Username or Password"
        )

    return render_template_string(LOGIN_PAGE)

@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/")

    return render_template_string(DASHBOARD)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/slots")
def slots():
    return jsonify(parking_slots)

@app.route("/allocate", methods=["POST"])
def allocate():

    for slot in parking_slots:
        if slot["status"] == "free":
            slot["status"] = "occupied"
            return jsonify({
                "message": f"✅ Slot {slot['id']} Allocated"
            })

    return jsonify({
        "message": "❌ No Free Slots Available"
    })

@app.route("/release/<slot_id>", methods=["POST"])
def release(slot_id):

    for slot in parking_slots:
        if slot["id"].lower() == slot_id.lower():
            slot["status"] = "free"

            return jsonify({
                "message": f"✅ Slot {slot_id} Released"
            })

    return jsonify({
        "message": "❌ Slot Not Found"
    })

if __name__ == "__main__":
    app.run(debug=True)