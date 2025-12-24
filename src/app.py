import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from dbscript import init_db

DB_PATH = "cng445.db"

app = Flask(__name__)
app.secret_key = "dev"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def is_valid_password(pw: str) -> bool:
    if len(pw) < 10:
        return False
    has_upper = any(c.isupper() for c in pw)
    has_lower = any(c.islower() for c in pw)
    has_digit = any(c.isdigit() for c in pw)
    return has_upper and has_lower and has_digit


@app.route("/", methods=["GET"])
def home():
    if not session.get("username"):
        return redirect(url_for("login"))

    conn = get_db()
    societies = conn.execute(
        "SELECT societyID, name FROM Societies ORDER BY name"
    ).fetchall()
    conn.close()

    return render_template(
        "index.html",
        societies=societies,
        user=session.get("username"),
        is_admin=session.get("is_admin", False),
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    errors: list[str] = []
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not username or not password:
            errors.append("Username and password are required.")
        else:
            conn = get_db()
            user = conn.execute(
                "SELECT * FROM Users WHERE username = ?", (username,)
            ).fetchone()
            conn.close()
            if not user:
                errors.append("Invalid username.")
            elif not check_password_hash(user["password_hash"], password):
                errors.append("Incorrect password.")
            else:
                session["username"] = user["username"]
                session["is_admin"] = bool(user["is_admin"])
                return redirect(url_for("home"))
    return render_template("login.html", errors=errors)


@app.route("/register", methods=["GET", "POST"])
def register():
    errors: list[str] = []
    form = {"fullname": "", "email": "", "username": ""}

    if request.method == "POST":
        fullname = request.form.get("fullname", "").strip()
        email = request.form.get("email", "").strip()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        password_again = request.form.get("password_again", "")

        form.update({"fullname": fullname, "email": email, "username": username})

        if not fullname:
            errors.append("Full name is required.")
        if not email:
            errors.append("Email address is required.")
        if not username:
            errors.append("Username is required.")
        if not password:
            errors.append("Password is required.")
        if password and password_again and password != password_again:
            errors.append("Passwords do not match.")
        if password and not is_valid_password(password):
            errors.append(
                "Password must be at least 10 characters and include upper, lower, and a digit."
            )

        if not errors:
            is_admin = 1 if email.lower().startswith("reg") else 0
            try:
                conn = get_db()
                conn.execute(
                    "INSERT INTO Users(username, password_hash, fullname, email, is_admin) VALUES(?,?,?,?,?)",
                    (
                        username,
                        generate_password_hash(password),
                        fullname,
                        email,
                        is_admin,
                    ),
                )
                conn.commit()
                conn.close()
                return redirect(url_for("confirm", username=username))
            except sqlite3.IntegrityError:
                errors.append("Username is already taken.")

    return render_template("register.html", errors=errors, form=form)


@app.route("/confirm")
def confirm():
    username = request.args.get("username")
    conn = get_db()
    user = conn.execute(
        "SELECT username, fullname, email, is_admin FROM Users WHERE username = ?",
        (username,),
    ).fetchone()
    conn.close()
    return render_template("confirm.html", user=user)


@app.route("/events", methods=["GET", "POST"])
def events():
    if not session.get("is_admin"):
        return redirect(url_for("home"))

    errors: list[str] = []
    conn = get_db()
    societies = conn.execute(
        "SELECT societyID, name FROM Societies ORDER BY name"
    ).fetchall()

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        time_date = request.form.get("time_date", "").strip()
        description = request.form.get("description", "").strip()
        is_paid = request.form.get("fee_radio") == "paid"
        fee_val = request.form.get("fee", "").strip()
        selected_societies = request.form.getlist("societies")

        if not name:
            errors.append("Event name is required.")
        if not time_date:
            errors.append("Time & Date is required.")
        if not description:
            errors.append("Description is required.")
        if not selected_societies:
            errors.append("Select at least one society.")
        if is_paid:
            try:
                fee = float(fee_val)
            except ValueError:
                errors.append("Fee must be a number.")
                fee = None
        else:
            fee = None

        if not errors:
            try:
                cur = conn.cursor()
                cur.execute(
                    "INSERT INTO Events(name, time_date, description, is_paid, fee, created_by) VALUES(?,?,?,?,?,?)",
                    (
                        name,
                        time_date,
                        description,
                        1 if is_paid else 0,
                        fee,
                        session["username"],
                    ),
                )
                event_id = cur.lastrowid
                for sid in selected_societies:
                    cur.execute(
                        "INSERT INTO EventSociety(eventID, societyID) VALUES(?,?)",
                        (event_id, int(sid)),
                    )
                conn.commit()
            except sqlite3.IntegrityError:
                errors.append("Event name must be unique.")

    my_events = conn.execute(
        "SELECT e.eventID, e.name, e.time_date, e.description, e.is_paid, e.fee, GROUP_CONCAT(s.name) AS societies "
        "FROM Events e "
        "LEFT JOIN EventSociety es ON e.eventID = es.eventID "
        "LEFT JOIN Societies s ON es.societyID = s.societyID "
        "WHERE e.created_by = ? "
        "GROUP BY e.eventID ORDER BY e.eventID DESC",
        (session["username"],),
    ).fetchall()
    conn.close()

    return render_template(
        "events.html", errors=errors, societies=societies, events=my_events
    )


@app.route("/events/delete/<int:event_id>")
def delete_event(event_id: int):
    if not session.get("username"):
        return redirect(url_for("home"))
    conn = get_db()
    conn.execute(
        "DELETE FROM Events WHERE eventID = ? AND created_by = ?",
        (event_id, session["username"]),
    )
    conn.commit()
    conn.close()
    return redirect(url_for("events"))


@app.route("/societies", methods=["GET", "POST"])
def manage_societies():
    if not session.get("is_admin"):
        return redirect(url_for("home"))

    errors: list[str] = []
    conn = get_db()
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if not name:
            errors.append("Society name is required.")
        else:
            try:
                conn.execute("INSERT INTO Societies(name) VALUES(?)", (name,))
                conn.commit()
            except sqlite3.IntegrityError:
                errors.append("Society name must be unique.")

    societies = conn.execute(
        "SELECT s.societyID, s.name, COUNT(es.eventID) AS event_count "
        "FROM Societies s "
        "LEFT JOIN EventSociety es ON s.societyID = es.societyID "
        "GROUP BY s.societyID, s.name ORDER BY s.name"
    ).fetchall()
    conn.close()
    return render_template("manage_societies.html", errors=errors, societies=societies)


@app.route("/profile", methods=["GET", "POST"])
def profile():
    if not session.get("username"):
        return redirect(url_for("home"))
    errors: list[str] = []
    conn = get_db()
    if request.method == "POST":
        fullname = request.form.get("fullname", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        if not fullname:
            errors.append("Full name is required.")
        if not email:
            errors.append("Email is required.")
        if password and not is_valid_password(password):
            errors.append(
                "Password must be at least 10 characters and include upper, lower, and a digit."
            )
        if not errors:
            if password:
                conn.execute(
                    "UPDATE Users SET fullname = ?, email = ?, password_hash = ? WHERE username = ?",
                    (
                        fullname,
                        email,
                        generate_password_hash(password),
                        session["username"],
                    ),
                )
            else:
                conn.execute(
                    "UPDATE Users SET fullname = ?, email = ? WHERE username = ?",
                    (fullname, email, session["username"]),
                )
            conn.commit()

    user = conn.execute(
        "SELECT username, fullname, email FROM Users WHERE username = ?",
        (session["username"],),
    ).fetchone()
    conn.close()
    return render_template("profile.html", errors=errors, user=user)


@app.route("/search", methods=["POST"])
def search():
    if not session.get("username"):
        return redirect(url_for("login"))

    keywords_raw = request.form.get("keywords", "").strip()
    society_id = request.form.get("society_select", "all")
    keywords = [kw for kw in keywords_raw.split() if kw]

    conn = get_db()
    results_by_society = {}
    if society_id == "all":
        societies = conn.execute(
            "SELECT societyID, name FROM Societies ORDER BY name"
        ).fetchall()
        for s in societies:
            q = (
                "SELECT e.eventID, e.name, e.time_date, e.description FROM Events e "
                "JOIN EventSociety es ON e.eventID = es.eventID "
                "WHERE es.societyID = ?"
            )
            params = [s["societyID"]]
            rows = conn.execute(q, params).fetchall()
            filtered: list[str] = []
            for r in rows:
                hay = f"{r['name']} {r['time_date']} {r['description']}".lower()
                if not keywords or any(kw.lower() in hay for kw in keywords):
                    filtered.append(r)
            results_by_society[s["name"]] = filtered
        conn.close()
        return render_template(
            "search.html", grouped=True, results_by_society=results_by_society
        )
    else:
        q = (
            "SELECT e.eventID, e.name, e.time_date, e.description FROM Events e "
            "JOIN EventSociety es ON e.eventID = es.eventID "
            "WHERE es.societyID = ?"
        )
        rows = conn.execute(q, (int(society_id),)).fetchall()
        conn.close()
        filtered = []
        for r in rows:
            hay = f"{r['name']} {r['time_date']} {r['description']}".lower()
            if not keywords or any(kw.lower() in hay for kw in keywords):
                filtered.append(r)
        return render_template("search.html", grouped=False, results=filtered)


@app.route("/event/<int:event_id>")
def event_details(event_id: int):
    conn = get_db()
    event = conn.execute(
        "SELECT e.*, GROUP_CONCAT(s.name) AS societies FROM Events e "
        "LEFT JOIN EventSociety es ON e.eventID = es.eventID "
        "LEFT JOIN Societies s ON es.societyID = s.societyID "
        "WHERE e.eventID = ? GROUP BY e.eventID",
        (event_id,),
    ).fetchone()
    conn.close()
    return render_template("event_details.html", event=event)


@app.route("/browse")
def browse():
    if not session.get("username"):
        return redirect(url_for("login"))

    conn = get_db()
    events = conn.execute(
        "SELECT e.eventID, e.name, e.time_date, e.description, e.is_paid, e.fee, GROUP_CONCAT(s.name) AS societies "
        "FROM Events e "
        "LEFT JOIN EventSociety es ON e.eventID = es.eventID "
        "LEFT JOIN Societies s ON es.societyID = s.societyID "
        "GROUP BY e.eventID ORDER BY e.eventID DESC"
    ).fetchall()

    societies = conn.execute(
        "SELECT societyID, name FROM Societies ORDER BY name"
    ).fetchall()
    conn.close()

    return render_template("browse.html", events=events, societies=societies)


if __name__ == "__main__":
    try:
        init_db()
        print("[+] Database initialization successful")
    except Exception as e:
        print("[-] Exception occured %s" % (e))
    finally:
        app.run(debug=True)
