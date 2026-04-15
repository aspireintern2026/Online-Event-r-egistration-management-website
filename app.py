from flask import Flask, render_template, request, redirect, session, send_file
import sqlite3
import csv
import os

app = Flask(__name__)
app.secret_key = "secret123"

# 🔹 Database connection
def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

# 🔹 Create tables
def init_db():
    conn = get_db()

    conn.execute('''
    CREATE TABLE IF NOT EXISTS events(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        date TEXT,
        location TEXT,
        time TEXT,
        description TEXT
    )
    ''')

    conn.execute('''
    CREATE TABLE IF NOT EXISTS participants(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        mobile TEXT,
        event_id INTEGER
    )
    ''')

    conn.commit()
    conn.close()

# 🔹 HOME
@app.route('/')
def index():
    conn = get_db()
    events = conn.execute("SELECT * FROM events").fetchall()
    conn.close()
    return render_template("index.html", events=events)

# 🔹 ABOUT
@app.route('/about')
def about():
    return render_template('about.html')

# 🔹 EVENT DETAILS
@app.route('/event/<int:id>')
def event_details(id):
    conn = get_db()
    event = conn.execute("SELECT * FROM events WHERE id=?", (id,)).fetchone()
    conn.close()
    return render_template("event_details.html", event=event)

# 🔹 REGISTER PAGE
@app.route('/register/<int:event_id>')
def register(event_id):
    return render_template("register.html", event_id=event_id)

# 🔹 SAVE REGISTRATION
@app.route('/submit', methods=['POST'])
def submit():
    name = request.form['name']
    email = request.form['email']
    mobile = request.form['mobile']
    event_id = request.form['event_id']

    conn = get_db()
    conn.execute(
        "INSERT INTO participants (name,email,mobile,event_id) VALUES (?,?,?,?)",
        (name, email, mobile, event_id)
    )
    conn.commit()
    conn.close()

    return render_template("success.html")

# 🔹 USER LOGIN
@app.route('/user_login', methods=['GET', 'POST'])
def user_login():
    if request.method == 'POST':
        session['user'] = request.form['email']
        return redirect('/user')
    return render_template('user_login.html')

# 🔹 USER DASHBOARD
@app.route('/user')
def user_dashboard():
    if 'user' not in session:
        return redirect('/user_login')

    conn = get_db()
    events = conn.execute("SELECT * FROM events").fetchall()

    registrations = conn.execute('''
        SELECT participants.*, events.name as event_name
        FROM participants
        JOIN events ON participants.event_id = events.id
    ''').fetchall()

    conn.close()

    return render_template("user.html", events=events, registrations=registrations)

# 🔹 ADMIN LOGIN
@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == "rajakaviya200612@gmail.com" and password == "Kaviya@1206":
            session['admin'] = username
            return redirect('/dashboard')
        else:
            return "Invalid Admin Login ❌"

    return render_template('admin_login.html')

# 🔹 ADMIN DASHBOARD
@app.route('/dashboard')
def dashboard():
    if 'admin' not in session:
        return redirect('/admin_login')

    conn = get_db()

    events = conn.execute("SELECT * FROM events").fetchall()

    participants = conn.execute('''
        SELECT participants.*, events.name as event_name
        FROM participants
        JOIN events ON participants.event_id = events.id
    ''').fetchall()

    conn.close()

    return render_template("admin_dashboard.html", events=events, participants=participants)

# 🔹 ADD EVENT
@app.route('/add_event', methods=['POST'])
def add_event():
    name = request.form['name']
    date = request.form['date']
    location = request.form['location']
    time = request.form['time']
    description = request.form['description']

    conn = get_db()
    conn.execute(
        "INSERT INTO events (name,date,location,time,description) VALUES (?,?,?,?,?)",
        (name, date, location, time, description)
    )
    conn.commit()
    conn.close()

    return redirect('/dashboard')

# 🔹 EDIT EVENT
@app.route('/edit_event/<int:id>')
def edit_event(id):
    if 'admin' not in session:
        return redirect('/admin_login')

    conn = get_db()
    event = conn.execute("SELECT * FROM events WHERE id=?", (id,)).fetchone()
    conn.close()

    return render_template("edit_event.html", event=event)

# 🔹 UPDATE EVENT
@app.route('/update_event/<int:id>', methods=['POST'])
def update_event(id):
    name = request.form['name']
    date = request.form['date']
    location = request.form['location']
    time = request.form['time']
    description = request.form['description']

    conn = get_db()
    conn.execute("""
        UPDATE events
        SET name=?, date=?, location=?, time=?, description=?
        WHERE id=?
    """, (name, date, location, time, description, id))
    conn.commit()
    conn.close()

    return redirect('/dashboard')

# 🔹 DELETE EVENT
@app.route('/delete_event/<int:id>')
def delete_event(id):
    conn = get_db()
    conn.execute("DELETE FROM events WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect('/dashboard')

# 🔹 DELETE PARTICIPANT
@app.route('/delete_participant/<int:id>')
def delete_participant(id):
    conn = get_db()
    conn.execute("DELETE FROM participants WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect('/dashboard')

# 🔹 EXPORT CSV (ONLY ONE VERSION)
@app.route('/export')
def export():
    if 'admin' not in session:
        return redirect('/admin_login')

    conn = get_db()

    data = conn.execute('''
        SELECT participants.id,
               participants.name,
               participants.email,
               participants.mobile,
               events.name
        FROM participants
        JOIN events ON participants.event_id = events.id
    ''').fetchall()

    conn.close()

    os.makedirs("exports", exist_ok=True)

    file_path = "exports/registrations.csv"

    with open(file_path, "w", newline="", encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Name", "Email", "Mobile", "Event"])

        for row in data:
            writer.writerow(row)

    return send_file(file_path, as_attachment=True)

# 🔹 LOGOUT
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# 🔹 RUN
if __name__ == "__main__":
    init_db()
    app.run(debug=True)