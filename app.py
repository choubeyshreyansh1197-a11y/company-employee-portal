from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import date

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev-key"  # for flash messages
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///company.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# ----------------- MODELS -----------------
class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    department = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(120), nullable=False)
    joining_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default="Active")  # Active / Resigned

    attendances = db.relationship("Attendance", backref="employee", lazy=True)
    contributions = db.relationship("Contribution", backref="employee", lazy=True)


class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), nullable=False)  # Present / Absent / Leave
    employee_id = db.Column(db.Integer, db.ForeignKey("employee.id"), nullable=False)


class Contribution(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    description = db.Column(db.Text, nullable=False)
    hours_spent = db.Column(db.Float, nullable=True)
    employee_id = db.Column(db.Integer, db.ForeignKey("employee.id"), nullable=False)


# ----------------- ROUTES -----------------
@app.route("/")
def index():
    total_employees = Employee.query.count()
    total_attendance = Attendance.query.count()
    total_contributions = Contribution.query.count()
    recent_employees = Employee.query.order_by(Employee.id.desc()).limit(5).all()

    return render_template(
        "index.html",
        total_employees=total_employees,
        total_attendance=total_attendance,
        total_contributions=total_contributions,
        recent_employees=recent_employees,
    )


# ----- EMPLOYEES -----
@app.route("/employees")
def employees():
    all_employees = Employee.query.order_by(Employee.id).all()
    return render_template("employees.html", employees=all_employees)


@app.route("/employees/add", methods=["GET", "POST"])
def add_employee():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        department = request.form.get("department")
        role = request.form.get("role")
        joining_date_str = request.form.get("joining_date")
        status = request.form.get("status")

        if not (name and email and department and role and joining_date_str):
            flash("Please fill all required fields.", "danger")
            return redirect(url_for("add_employee"))

        try:
            joining_date = date.fromisoformat(joining_date_str)  # yyyy-mm-dd
        except ValueError:
            flash("Invalid joining date format.", "danger")
            return redirect(url_for("add_employee"))

        new_emp = Employee(
            name=name,
            email=email,
            department=department,
            role=role,
            joining_date=joining_date,
            status=status or "Active",
        )

        db.session.add(new_emp)
        db.session.commit()
        flash("Employee added successfully!", "success")
        return redirect(url_for("employees"))

    return render_template("add_employee.html")


@app.route("/employees/<int:employee_id>")
def employee_detail(employee_id):
    emp = Employee.query.get_or_404(employee_id)
    return render_template("employee_detail.html", employee=emp)


# ----- ATTENDANCE -----
@app.route("/attendance/add", methods=["GET", "POST"])
def add_attendance():
    employees = Employee.query.all()

    if request.method == "POST":
        employee_id = request.form.get("employee_id")
        date_str = request.form.get("date")
        status = request.form.get("status")

        if not (employee_id and date_str and status):
            flash("Please fill all fields.", "danger")
            return redirect(url_for("add_attendance"))

        try:
            attendance_date = date.fromisoformat(date_str)
        except ValueError:
            flash("Invalid date format.", "danger")
            return redirect(url_for("add_attendance"))

        att = Attendance(
            employee_id=int(employee_id),
            date=attendance_date,
            status=status,
        )

        db.session.add(att)
        db.session.commit()
        flash("Attendance saved!", "success")
        return redirect(url_for("employees"))

    return render_template("add_attendance.html", employees=employees)


# ----- CONTRIBUTIONS -----
@app.route("/contribution/add", methods=["GET", "POST"])
def add_contribution():
    employees = Employee.query.all()

    if request.method == "POST":
        employee_id = request.form.get("employee_id")
        date_str = request.form.get("date")
        description = request.form.get("description")
        hours_str = request.form.get("hours_spent")

        if not (employee_id and date_str and description):
            flash("Please fill all required fields.", "danger")
            return redirect(url_for("add_contribution"))

        try:
            contrib_date = date.fromisoformat(date_str)
        except ValueError:
            flash("Invalid date format.", "danger")
            return redirect(url_for("add_contribution"))

        hours_spent = float(hours_str) if hours_str else None

        contrib = Contribution(
            employee_id=int(employee_id),
            date=contrib_date,
            description=description,
            hours_spent=hours_spent,
        )

        db.session.add(contrib)
        db.session.commit()
        flash("Contribution saved!", "success")
        return redirect(url_for("employees"))

    return render_template("add_contribution.html", employees=employees)


if __name__ == "__main__":
    with app.app_context():
        db.create_all()  # creates company.db if not present
    app.run(debug=True)
