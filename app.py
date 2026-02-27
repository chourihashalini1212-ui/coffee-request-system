from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "supersecretkey"

# ------------------------
# Helper Function
# ------------------------

def generate_tracking_id():
    return "REQ-" + datetime.now().strftime("%Y%m%d%H%M%S")

# ------------------------
# Home Page
# ------------------------

@app.route("/")
def home():
    return render_template("home.html")

# ------------------------
# LOGIN
# ------------------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "1234":
            session["admin_logged_in"] = True
            return redirect(url_for("admin"))
        else:
            return "Invalid username or password"

    return render_template("login.html")

# ------------------------
# LOGOUT
# ------------------------

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ------------------------
# Request Form
# ------------------------

@app.route("/request", methods=["GET", "POST"])
def request_machine():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        department = request.form["department"]
        quantity = request.form["quantity"]

        tracking_id = generate_tracking_id()
        request_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO requests
            (tracking_id, employee_name, email, department, quantity, status, request_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (tracking_id, name, email, department, quantity, "Pending", request_date))

        conn.commit()
        conn.close()

        return f"""
        <h3>Request Submitted Successfully</h3>
        <p>Your Tracking ID:</p>
        <h2>{tracking_id}</h2>
        <a href="/">Go Home</a>
        """

    return render_template("request.html")

# ------------------------
# Track Request
# ------------------------

@app.route("/track", methods=["GET", "POST"])
def track_request():
    if request.method == "POST":
        tracking_id = request.form["tracking_id"]

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute("""
            SELECT status, employee_name, department, quantity, request_date, approval_date
            FROM requests
            WHERE tracking_id = ?
        """, (tracking_id,))

        result = cursor.fetchone()
        conn.close()

        return render_template("track.html", result=result)

    return render_template("track.html", result=None)

# ------------------------
# Admin Panel (PROTECTED)
# ------------------------

@app.route("/admin")
def admin():
    if not session.get("admin_logged_in"):
        return redirect(url_for("login"))

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM requests WHERE status='Pending'")
    data = cursor.fetchall()

    conn.close()
    return render_template("admin.html", requests=data)

# ------------------------
# APPROVE (PROTECTED)
# ------------------------

@app.route("/approve/<int:id>")
def approve(id):
    if not session.get("admin_logged_in"):
        return redirect(url_for("login"))

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    approval_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        UPDATE requests
        SET status='Approved', approval_date=?
        WHERE id=?
    """, (approval_date, id))

    conn.commit()
    conn.close()

    return redirect(url_for("admin"))

# ------------------------
# REJECT (PROTECTED)
# ------------------------

@app.route("/reject/<int:id>")
def reject(id):
    if not session.get("admin_logged_in"):
        return redirect(url_for("login"))

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE requests
        SET status='Rejected'
        WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect(url_for("admin"))

# ------------------------
# RUN APP
# ------------------------

if __name__ == "__main__":
    app.run(debug=True)