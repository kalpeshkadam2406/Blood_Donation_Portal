from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

# -------------------- APP SETUP --------------------
app = Flask(__name__)
app.secret_key = "your_secret_key"

# Database setup (SQLite)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///donation.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# -------------------- MODELS --------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # user or bloodbank

class Donor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    blood_group = db.Column(db.String(10), nullable=False)
    location = db.Column(db.String(120), nullable=False)
    contact = db.Column(db.String(20), nullable=False)
    hospital = db.Column(db.String(120), nullable=True)
    registered_by = db.Column(db.String(50), nullable=True)

class BloodStock(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    blood_group = db.Column(db.String(10), nullable=False)
    units = db.Column(db.Integer, default=0)
    hospital = db.Column(db.String(120), nullable=False)  # Blood bank name

class SOSRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    requested_by = db.Column(db.String(50), nullable=False)
    blood_group = db.Column(db.String(10), nullable=False)
    location = db.Column(db.String(120), nullable=False)
    status = db.Column(db.String(20), default="pending")  # pending/fulfilled/cancelled
    date_requested = db.Column(db.DateTime, default=datetime.utcnow)

# -------------------- ROUTES --------------------
@app.route("/")
def index():
    if "username" in session:
        role = session.get("role")
        if role == "bloodbank":
            return redirect(url_for("bloodbank_dashboard"))
        else:
            return redirect(url_for("user_dashboard"))
    return redirect(url_for("login"))

# SIGNUP
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        fullname = request.form.get("fullname")
        username = request.form.get("username")
        email = request.form.get("email")
        phone = request.form.get("phone")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")
        role = request.form.get("role")

        if password != confirm_password:
            flash("Passwords do not match!", "danger")
            return redirect(url_for("signup"))

        hashed_password = generate_password_hash(password)

        try:
            user = User(fullname=fullname, username=username, email=email,
                        phone=phone, password=hashed_password, role=role)
            db.session.add(user)
            db.session.commit()
            flash(f"Signup successful as {role}! Please login.", "success")
            return redirect(url_for("login"))
        except Exception as e:
            print("Signup error:", e)
            flash("Username or email already exists!", "danger")
            return redirect(url_for("signup"))

    return render_template("signup.html")

# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            session["username"] = username
            session["role"] = user.role
            flash("Login successful!", "success")
            if user.role == "bloodbank":
                return redirect(url_for("bloodbank_dashboard"))
            else:
                return redirect(url_for("user_dashboard"))
        else:
            flash("Invalid username or password!", "danger")
            return redirect(url_for("login"))

    return render_template("login.html")

# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("login"))

# -------------------- USER DASHBOARD --------------------
@app.route("/user_dashboard")
def user_dashboard():
    if "username" not in session or session.get("role") != "user":
        flash("Please log in first.", "danger")
        return redirect(url_for("login"))

    user = User.query.filter_by(username=session["username"]).first()
    donors = Donor.query.filter_by(registered_by=user.username).all()
    sos_requests = SOSRequest.query.order_by(SOSRequest.date_requested.desc()).all()
    return render_template("user_dashboard.html", user=user, donors=donors, sos_requests=sos_requests)

# -------------------- BLOOD BANK DASHBOARD --------------------
@app.route("/bloodbank_dashboard")
def bloodbank_dashboard():
    if "username" not in session or session.get("role") != "bloodbank":
        flash("Please log in first.", "danger")
        return redirect(url_for("login"))

    user = User.query.filter_by(username=session["username"], role="bloodbank").first()
    donors = Donor.query.filter_by(hospital=user.fullname).all()
    stock = BloodStock.query.filter_by(hospital=user.fullname).all()
    sos_requests = SOSRequest.query.order_by(SOSRequest.date_requested.desc()).all()

    return render_template("bloodbank_dashboard.html", user=user, donors=donors, stock=stock, sos_requests=sos_requests)

# -------------------- DONOR MANAGEMENT --------------------
@app.route("/register_donar", methods=["GET", "POST"])
def register_donar():
    # Determine redirect page after registration
    next_page = request.args.get("next") or session.get("role", "user") == "bloodbank" and "bloodbank_dashboard" or "user_dashboard"

    if request.method == "POST":
        name = request.form.get("name")
        blood_group = request.form.get("blood_group")
        location = request.form.get("location")
        contact = request.form.get("contact")
        hospital = None

        # If bloodbank, assign hospital
        if session.get("role") == "bloodbank":
            hospital = User.query.filter_by(username=session["username"]).first().fullname

        new_donor = Donor(
            name=name,
            blood_group=blood_group,
            location=location,
            contact=contact,
            hospital=hospital,
            registered_by=session.get("username")
        )
        db.session.add(new_donor)
        db.session.commit()
        flash("Donor registered successfully!", "success")
        return redirect(url_for(next_page))

    return render_template("register_donar.html", next_page=next_page)


@app.route("/edit_donor/<int:donor_id>", methods=["GET", "POST"])
def edit_donor(donor_id):
    donor = Donor.query.get_or_404(donor_id)
    if session.get("username") != donor.registered_by and session.get("role") != "bloodbank":
        flash("Unauthorized action.", "danger")
        return redirect(url_for("index"))

    if request.method == "POST":
        donor.name = request.form.get("name")
        donor.blood_group = request.form.get("blood_group")
        donor.location = request.form.get("location")
        donor.contact = request.form.get("contact")
        db.session.commit()
        flash("Donor updated successfully!", "success")
        return redirect(url_for("bloodbank_dashboard") if session.get("role")=="bloodbank" else url_for("user_dashboard"))

    return render_template("edit_donor.html", donor=donor)

@app.route("/delete_donor/<int:donor_id>")
def delete_donor(donor_id):
    donor = Donor.query.get_or_404(donor_id)
    if session.get("username") != donor.registered_by and session.get("role") != "bloodbank":
        flash("Unauthorized action.", "danger")
        return redirect(url_for("index"))

    db.session.delete(donor)
    db.session.commit()
    flash("Donor deleted successfully!", "success")
    return redirect(url_for("bloodbank_dashboard") if session.get("role")=="bloodbank" else url_for("user_dashboard"))

# -------------------- BLOOD STOCK MANAGEMENT --------------------
@app.route("/register_stock", methods=["GET", "POST"])
def register_stock():
    if "username" not in session or session.get("role") != "bloodbank":
        flash("Unauthorized action.", "danger")
        return redirect(url_for("login"))

    user = User.query.filter_by(username=session["username"]).first()

    if request.method == "POST":
        blood_group = request.form.get("blood_group")
        units_str = request.form.get("units", "0")
        try:
            units = int(units_str)
        except ValueError:
            flash("Please enter a valid number of units.", "danger")
            return redirect(url_for("register_stock"))

        if units <= 0:
            flash("Units must be greater than zero.", "danger")
            return redirect(url_for("register_stock"))

        stock = BloodStock.query.filter_by(hospital=user.fullname, blood_group=blood_group).first()
        if stock:
            stock.units += units
        else:
            stock = BloodStock(blood_group=blood_group, units=units, hospital=user.fullname)
            db.session.add(stock)

        db.session.commit()
        flash(f"{units} units of {blood_group} registered successfully!", "success")
        return redirect(url_for("bloodbank_dashboard"))

    return render_template("register_stock.html")

@app.route("/update_stock", methods=["POST"])
def update_stock():
    # Check if logged-in bloodbank
    if "username" not in session or session.get("role") != "bloodbank":
        flash("Unauthorized action.", "danger")
        return redirect(url_for("login"))

    user = User.query.filter_by(username=session["username"]).first()

    # Get form data
    blood_group = request.form.get("blood_group")
    units_str = request.form.get("units", "").strip()

    if not blood_group:
        flash("Blood group is required.", "danger")
        return redirect(url_for("bloodbank_dashboard"))

    try:
        units = int(units_str)
    except ValueError:
        flash("Please enter a valid number of units.", "danger")
        return redirect(url_for("bloodbank_dashboard"))

    if units < 0:
        flash("Units cannot be negative.", "danger")
        return redirect(url_for("bloodbank_dashboard"))

    # 🔑 Match BloodStock correctly
    stock = BloodStock.query.filter_by(hospital=user.fullname, blood_group=blood_group).first()
    if not stock:
        # fallback if hospital field isn't there
        stock = BloodStock.query.filter_by(blood_group=blood_group).first()

    if stock:
        stock.units = units
        db.session.commit()
        flash(f"Stock for {blood_group} updated to {units} units.", "success")
    else:
        flash(f"No stock found for {blood_group}.", "danger")

    return redirect(url_for("bloodbank_dashboard"))



@app.route("/delete_stock/<blood_group>")
def delete_stock(blood_group):
    if "username" not in session or session.get("role") != "bloodbank":
        flash("Unauthorized action.", "danger")
        return redirect(url_for("login"))

    user = User.query.filter_by(username=session["username"]).first()
    stock = BloodStock.query.filter_by(hospital=user.fullname, blood_group=blood_group).first()
    if stock:
        db.session.delete(stock)
        db.session.commit()
        flash(f"All stock for {blood_group} deleted successfully.", "success")
    else:
        flash(f"No stock found for {blood_group}.", "danger")

    return redirect(url_for("bloodbank_dashboard"))

# -------------------- SOS REQUESTS --------------------
@app.route('/sos', methods=['GET', 'POST'])
def sos():
    if request.method == 'POST':
        blood_group = request.form.get('blood_group')
        location = request.form.get('location')

        # Flexible search: case-insensitive, partial match
        query = Donor.query
        if blood_group:
            query = query.filter(Donor.blood_group.ilike(f"%{blood_group}%"))
        if location:
            query = query.filter(Donor.location.ilike(f"%{location}%"))
        results = query.all()

        # Determine redirect page to return after search
        redirect_page = session.get('role') == 'bloodbank' and 'bloodbank_dashboard' or 'user_dashboard'
        return render_template("sos_result.html", results=results, redirect_page=redirect_page)

    # GET request: show search form
    return render_template("sos.html")


@app.route("/update_sos_request/<int:request_id>", methods=["GET", "POST"])
def update_sos_request(request_id):
    sos_request = SOSRequest.query.get_or_404(request_id)

    if session.get("role") != "bloodbank":
        flash("Unauthorized action.", "danger")
        return redirect(url_for("index"))

    if request.method == "POST":
        status = request.form.get("status")
        if status:
            sos_request.status = status
            db.session.commit()
            flash("SOS request status updated!", "success")
    return redirect(url_for("bloodbank_dashboard"))


@app.route("/send_sos", methods=["GET", "POST"])
def send_sos():
    if "username" not in session:
        flash("Please log in first.", "danger")
        return redirect(url_for("login"))

    if request.method == "POST":
        blood_group = request.form.get("blood_group")
        location = request.form.get("location")

        if not blood_group or not location:
            flash("Please select blood group and enter location.", "danger")
            return redirect(url_for("send_sos"))

        sos = SOSRequest(
            requested_by=session["username"],
            blood_group=blood_group,
            location=location
        )
        db.session.add(sos)
        db.session.commit()
        flash("SOS request sent successfully!", "success")
        return redirect(url_for("user_dashboard"))

    return render_template("send_sos.html")

# -------------------- MAIN --------------------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
