from flask import Flask, request, redirect, url_for
import sqlite3
from html import escape

app = Flask(__name__)

# DATABASE
def get_db():
    conn = sqlite3.connect("bloodlink.db")
    conn.row_factory = sqlite3.Row
    return conn


def create_database():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS donors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        age INTEGER,
        blood TEXT NOT NULL,
        mobile TEXT NOT NULL,
        city TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS requesters (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        mobile TEXT NOT NULL,
        city TEXT NOT NULL
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS blood_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        blood TEXT NOT NULL,
        hospital TEXT NOT NULL,
        city TEXT NOT NULL,
        units INTEGER NOT NULL,
        mobile TEXT DEFAULT '',
        latitude REAL,
        longitude REAL,
        status TEXT DEFAULT 'Pending'
    )
    """)
    columns = [row[1] for row in cur.execute(
        "PRAGMA table_info(blood_requests)"
    ).fetchall()]

    if "mobile" not in columns:
       cur.execute("ALTER TABLE blood_requests ADD COLUMN mobile TEXT DEFAULT ''")

    if "latitude" not in columns:
        cur.execute("ALTER TABLE blood_requests ADD COLUMN latitude REAL ''")

    if "longitude" not in columns:
         cur.execute("ALTER TABLE blood_requests ADD COLUMN longitude REAL ''")

    cur.execute("PRAGMA table_info(donors)")
    columns = [row[1] for row in cur.fetchall()]

    if "age" not in columns:
        cur.execute("ALTER TABLE donors ADD COLUMN age INTEGER")

    cur.execute("PRAGMA table_info(donors)")
    columns = [row[1] for row in cur.fetchall()]

    if "mobile" not in columns:
      cur.execute("ALTER TABLE donors ADD COLUMN mobile TEXT")

    conn.commit()
    conn.close()

# COMMON DESIGN
def page(title, content):
    template = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>PAGE_TITLE - BloodLink</title>

        <style>
        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #080303;
            color: white;
        }

        header {
            background: #100505;
            border-bottom: 2px solid #e50920;
            padding: 15px 4%;
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 12px;
        }

        .logo {
            font-size: 27px;
            font-weight: bold;
        }

        .logo span {
            color: #ff202d;
        }

        .drop {
            display: inline-block;
            animation: beat 1.2s infinite;
        }

        @keyframes beat {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.2); }
        }

        nav a {
            color: white;
            text-decoration: none;
            margin: 7px;
            font-weight: bold;
            display: inline-block;
        }

        nav a:hover {
            color: #ff3030;
        }

        .hero {
            padding: 45px 20px 25px;
            text-align: center;
            background:
                radial-gradient(ellipse at center, #581010, #170404 65%, #080303);
        }

        .hero h1 {
            font-size: clamp(40px, 7vw, 85px);
            margin: 15px 0;
            font-style: italic;
        }

        .hero h1 span {
            color: #ff202d;
        }

        .hero p {
            font-size: 21px;
            color: #eeeeee;
        }

        .hero-logo {
            font-size: 75px;
            animation: beat 1.2s infinite;
        }

        .emergency {
            max-width: 1100px;
            margin: 20px auto;
            padding: 22px;
            background: linear-gradient(90deg, #390808, #a60012);
            border: 2px solid #ff2525;
            border-radius: 22px;
            display: flex;
            justify-content: space-around;
            align-items: center;
            gap: 15px;
            flex-wrap: wrap;
        }

        .emergency h2 {
            margin: 5px;
        }

        .emergency p {
            margin: 5px;
        }

        .emergency a {
            background: white;
            color: #e00018;
            padding: 15px 25px;
            border-radius: 35px;
            font-weight: bold;
             text-decoration: none;
        }

        .cards {
            max-width: 1500px;
            margin: 20px auto;
            padding: 10px 4%;
            display: grid;
            grid-template-columns: repeat(5, 1fr);
            gap: 20px;
        }

        .card {
            background: linear-gradient(145deg, #3b1010, #150707);
            border: 2px solid #e71928;
            border-radius: 22px;
            padding: 23px 12px;
            text-align: center;
            transition: 0.3s;
            text-decoration: none;
            color: white;
        }

        .card:hover {
            transform: translateY(-9px);
            box-shadow: 0 0 25px #e71928;
        }

        .card .symbol {
            font-size: 48px;
            margin-bottom: 10px;
        }

        .card h2 {
            font-size: 20px;
        }

        .card p {
            color: #dddddd;
        }

        .arrow {
            background: #ed202e;
            display: inline-block;
            border-radius: 50%;
            padding: 8px 12px;
        }

        .blood-groups {
            text-align: center;
            padding: 20px;
            border-top: 1px solid #8e1111;
            border-bottom: 1px solid #8e1111;
            color: #ff5555;
            font-size: 22px;
            word-spacing: 20px;
        }

        .main-box {
            background: linear-gradient(145deg, #301010, #120707);
            border: 1px solid #e71928;
            box-shadow: 0 0 25px #300909;
            border-radius: 18px;
            padding: 30px;
            margin: 40px auto;
            max-width: 650px;
            width: 92%;
            text-align: center;
        }

        .main-box h2 {
            color: #ff414b;
        }

        input, select {
            width: 95%;
            padding: 14px;
            margin: 10px 0;
            border: 1px solid #a83232;
            border-radius: 9px;
            background: #261313;
            color: white;
            font-size: 16px;
        }

        input::placeholder {
            color: #d5aaaa;
        }

        button, .btn {
            display: inline-block;
            padding: 13px 25px;
            margin: 10px 5px;
            background: linear-gradient(90deg, #c90018, #ff303d);
            border: none;
            border-radius: 9px;
            color: white;
            font-weight: bold;
            font-size: 16px;
            cursor: pointer;
            text-decoration: none;
        }

        button:hover, .btn:hover {
            background: #ff5555;
        }

        .result {
            background: #351414;
            border: 1px solid #a83232;
            padding: 15px;
            border-radius: 10px;
            margin: 12px 0;
            text-align: left;
        }

        footer {
            text-align: center;
            padding: 25px;
            margin-top: 30px;
            border-top: 1px solid #8e1111;
            color: #ddd;
        }

        @media(max-width: 900px) {
            .cards {
                grid-template-columns: repeat(2, 1fr);
            }
        }

        @media(max-width: 500px) {
            .cards {
                grid-template-columns: 1fr;
            }
            header {
                justify-content: center;
            }
            nav {
                text-align: center;
            }
        }
        </style>
    </head>

    <body>

    <header>
        <div class="logo">
            <span class="drop">🩸</span> Blood<span>Link</span>
        </div>

        <nav>
            <a href="/">⌂ Home</a>
            <a href="/about">ⓘ About</a>
            <a href="/contact">☎️ Contact</a>
        </nav>
    </header>

    PAGE_CONTENT

    <footer>
        🩸 BloodLink | Blood Donor & Emergency Request System
        <p>Every Drop Saves a Life ❤️</p>
    </footer>

    </body>
    </html>
    """

    return (template
            .replace("PAGE_TITLE", escape(str(title)))
            .replace("PAGE_CONTENT", content))


# HOME PAGE
@app.route("/")
def home():
    content = """
    <section class="hero">

        <div class="hero-logo">🩸</div>

        <h1>Blood<span>Link</span></h1>

        <h2>Every Drop Saves a Life</h2>

        <p>Connecting Donors • Saving Lives</p>

    </section>

    <section class="emergency">

        <div>
            <h2>🚨 Need Blood Urgently?</h2>
            <p>Find blood donors when every second matters.</p>
        </div>

        <a href="/blood-request">🩸 Request Blood Now ❯</a>

    </section>

    <section class="cards">

        <a href="/donor" class="card">
            <div class="symbol">👤➕</div>
            <h2>Donor Registration</h2>
            <p>Be a Hero. Donate Blood.</p>
            <span class="arrow">➜</span>
        </a>

        <a href="/requester" class="card">
            <div class="symbol">👥</div>
            <h2>Requester Registration</h2>
            <p>Request Blood Easily.</p>
            <span class="arrow">➜</span>
        </a>

        <a href="/blood-request" class="card">
            <div class="symbol">🩸</div>
            <h2>Blood Request</h2>
            <p>In Emergency? Request Here.</p>
            <span class="arrow">➜</span>
        </a>

        <a href="/search" class="card">
            <div class="symbol">🔍</div>
            <h2>Search Donors</h2>
            <p>Find Blood Donors Nearby.</p>
            <span class="arrow">➜</span>
        </a>

        <a href="/donors" class="card">
            <div class="symbol">👥</div>
            <h2>View Donors</h2>
            <p>Explore Registered Donors.</p>
            <span class="arrow">➜</span>
        </a>

    </section>

    <div class="blood-groups">
        🩸 A+ &nbsp; A- &nbsp; B+ &nbsp; B-
        &nbsp; Save Lives Together &nbsp;
        O+ &nbsp; O- &nbsp; AB+ &nbsp; AB-
    </div>

    <div style="text-align:center;padding:15px">
        <a class="btn" href="/requests">View Blood Requests</a>
    </div>
    """

    return page("Home Page", content)


# DONOR REGISTRATION
@app.route("/donor", methods=["GET", "POST"])
def donor():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        age = request.form.get("age", "")
        blood = request.form.get("blood", "")
        mobile = request.form.get("mobile", "").strip()
        city = request.form.get("city", "").strip()

        if not name or not age or not blood or not mobile or not city:
            return page("Error", "<h3>Please fill all fields.</h3>")

        conn = get_db()

        conn.execute("""
            INSERT INTO donors (name, age, blood, mobile, city)
            VALUES (?, ?, ?, ?, ?)
        """, (name, age, blood, mobile, city))

        conn.commit()
        conn.close()

        return page("Success", """
            <h2>Registration Successful!</h2>
            <h3>Thank you for becoming a Blood Donor ❤️</h3>
            <a class="btn" href="/">Back Home</a>
        """)

    content = """
    <div class="main-box">
        <h2>🩸 Donor Registration</h2>

        <form method="POST">
            <input name="name" placeholder="Donor Name" required>
            <input name="age" type="number" min="18" placeholder="Age" required>

            <select name="blood" required>
                <option value="">Select Blood Group</option>
                <option>A+</option><option>A-</option>
                <option>B+</option><option>B-</option>
                <option>O+</option><option>O-</option>
                <option>AB+</option><option>AB-</option>
            </select>

            <input name="mobile" placeholder="Mobile Number" required>
            <input name="city" placeholder="City" required>

            <button type="submit">Register Donor</button>
        </form>
    </div>
    """

    return page("Donor Registration", content)

# REQUESTER REGISTRATION
@app.route("/requester", methods=["GET","POST"])
def requester():

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        mobile = request.form.get("mobile", "").strip()
        city = request.form.get("city", "").strip()

        if not name or not mobile or not city:
            return page("Error", "<h3>Please fill all fields.</h3>")

        conn = get_db()
        conn.execute("""
            INSERT INTO requesters (name, mobile, city)
            VALUES (?, ?, ?)
        """, (name, mobile, city))
        conn.commit()
        conn.close()

        return page("Success", """
            <h2>Requester Registered Successfully!</h2>
            <a class="btn" href="/">Back Home</a>
        """)

    content = """
    <div class="main-box">
        <h2>Requester Registration</h2>

        <form method="POST">
            <input name="name" placeholder="Requester Name" required>
            <input name="mobile" placeholder="Mobile Number" required>
            <input name="city" placeholder="City" required>
            <button type="submit">Register Requester</button>
        </form>
    </div>
    """

    return page("Requester Registration", content)


# BLOOD REQUEST
@app.route("/blood-request", methods=["GET", "POST"])
def blood_request():

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        blood = request.form.get("blood", "")
        hospital = request.form.get("hospital", "").strip()
        city = request.form.get("city", "").strip()
        units = request.form.get("units", "")
        mobile = request.form.get("mobile", "").strip()
        latitude = request.form.get("latitude", "")
        longitude = request.form.get("longitude", "")




        if not name or not blood or not hospital or not city or not units or not mobile:
            return page("Error", "<h3>Please fill all fields.</h3>")

        if not units.isdigit() or int(units) < 1:
            return page("Error", "<h3>Enter a valid number of units.</h3>")

        conn = get_db()
        conn.execute("""
            INSERT INTO blood_requests
            (name, blood, hospital, city, units,mobile,latitude,longitude)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, blood, hospital, city, int(units),
              mobile,
              float(latitude)if latitude else None,
              float(longitude)if longitude else None,
))

        conn.commit()
        conn.close()

        return page("Success", """
            <h2>🚨 Blood Request Submitted!</h2>
            <h3>We hope you find a donor soon.</h3>
            <a class="btn" href="/">Back Home</a>
        """)

    content = """
    <div class="main-box">
        <h2>🚨 Emergency Blood Request</h2>

        <form method="POST">
            <input name="name" placeholder="Patient Name" required>

            <select name="blood" required>
                <option value="">Select Blood Group</option>
                <option>A+</option><option>A-</option>
                <option>B+</option><option>B-</option>
                <option>O+</option><option>O-</option>
                <option>AB+</option><option>AB-</option>
            </select>

            <input name="hospital" placeholder="Hospital Name" required>
            <input type="tel" name="mobile"
       placeholder="Patient Mobile Number"
       pattern="[0-9]{10}"
       maxlength="10" required>

<input type="text" id="location"
       placeholder="Patient Location"
       requireds>

<input type="hidden" name="latitude" id="latitude">
<input type="hidden" name="longitude" id="longitude">

<button type="button" onclick="getLocation()">
    📍 Get My Location
</button>
            <input name="city" placeholder="City" required>
            <input name="units" type="number" min="1"
                   placeholder="Units Required" required>

            <button type="submit">Submit Blood Request</button>
        </form>
    </div>
    """

    return page("Blood Request", content)


# SEARCH DONORS
@app.route("/search", methods=["GET", "POST"])
def search():

    donors = []

    if request.method == "POST":
        blood = request.form.get("blood", "")
        city = request.form.get("city", "").strip()

        conn = get_db()
        donors = conn.execute("""
            SELECT name, blood, city, mobile
            FROM donors
            WHERE blood = ? AND city = ? COLLATE NOCASE
        """, (blood, city)).fetchall()
        conn.close()

    content = """
    <div class="main-box">
        <h2>🔍 Search Blood Donors</h2>

        <form method="POST">
            <select name="blood" required>
                <option value="">Select Blood Group</option>
                <option>A+</option><option>A-</option>
                <option>B+</option><option>B-</option>
                <option>O+</option><option>O-</option>
                <option>AB+</option><option>AB-</option>
            </select>

            <input name="city" placeholder="Enter City" required>
            <button type="submit">Search Donors</button>
        </form>
    """

    for d in donors:
        content += f"""
        <div class="result">
            <h3>🩸 {escape(d['name'])}</h3>
            Blood Group: {escape(d['blood'])}<br>
            City: {escape(d['city'])}<br>
            Mobile: {escape(d['mobile'])}
        </div>
        """

    if request.method == "POST" and not donors:
        content += "<h3>No matching donors found.</h3>"

    content += "</div>"

    return page("Search Donors", content)

# VIEW DONORS
@app.route("/donors")
def view_donors():
    conn = get_db()
    columns = [row[1] for row in conn.execute("PRAGMA table_info(donors)").fetchall()]

    if "phone" in columns and "mobile" in columns:
        donors = conn.execute("""
            SELECT name, blood, city, mobile, phone FROM donors ORDER BY id DESC
        """).fetchall()
    elif "mobile" in columns:
        donors = conn.execute("""
            SELECT name, blood, city, mobile FROM donors ORDER BY id DESC
        """).fetchall()
    else:
        donors = conn.execute("""
            SELECT name, blood, city, phone FROM donors ORDER BY id DESC
        """).fetchall()

    conn.close()

    content = '<div class="main-box"><h2>Registered Donors</h2>'

    for d in donors:
        keys = d.keys()
        mobile_val = d["mobile"] if "mobile" in keys and d["mobile"] else ""
        phone_val = d["phone"] if "phone" in keys and d["phone"] else ""
        contact_no = mobile_val or phone_val or "Not provided"

        content += f"""
        <div class="result">
            <h3>🩸 {escape(d['name'] or '')}</h3>
            Blood Group: {escape(d['blood'] or '')}<br>
            City: {escape(d['city'] or '')}<br>
            Phone: {escape(str(contact_no))}
        </div>
        """

    if not donors:
        content += "<p>No donors registered yet.</p>"

    content += "</div>"

    return page("View Donors", content)

# VIEW BLOOD REQUESTS
@app.route("/requests")
def view_requests():

    conn = get_db()
    requests = conn.execute("""
        SELECT * FROM blood_requests ORDER BY id DESC
    """).fetchall()
    conn.close()

    content = '<div class="main-box"><h2>Blood Requests</h2>'

    for r in requests:
        content += f"""
        <div class="result">
            <h3>🚨 Patient: {escape(r['name'])}</h3>
            Blood Group: {escape(r['blood'])}<br>
            Hospital: {escape(r['hospital'])}<br>
            City: {escape(r['city'])}<br>
            Units: {r['units']}<br>
            Status: {escape(r['status'])}
        </div>
        """

    if not requests:
        content += "<p>No blood requests available.</p>"

    content += "</div>"

    return page("Blood Requests", content)


# ABOUT
@app.route("/about")
def about():
    content = """
    <div class="main-box">
        <h2>About BloodLink</h2>
        <h3>Every Drop Saves a Life ❤️</h3>
        <p>BloodLink connects blood donors with people
        who need blood during emergencies.</p>
    </div>
    """
    return page("About", content)


# CONTACT
@app.route("/contact")
def contact():
    content = """
    <div class="main-box">
        <h2>Contact BloodLink</h2>
        <p>Blood Donor & Emergency Request System</p>
        <p>For emergency blood requirements, submit
        a Blood Request through our application.</p>
    </div>
    """
    return page("Contact", content)


# RUN APPLICATION
if __name__ == "__main__":
    create_database()
    app.run(debug=True)
