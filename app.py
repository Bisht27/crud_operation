"""
app.py
------------------------------------------------------------
Main Flask application for the Employee Management System.

This file only handles:
    - Flask routes (URL endpoints)
    - Reading form data
    - Basic input validation
    - Calling helper functions from database.py

All database logic lives in database.py so this file stays
clean and easy to read.
------------------------------------------------------------
"""

from flask import Flask, render_template, request, redirect, url_for, flash

import database  # Our reusable database helper module

# ------------------------------------------------------------
# Flask application setup
# ------------------------------------------------------------
app = Flask(__name__)

# A secret key is required for flash messages (Bootstrap alerts).
# In a real project, load this from an environment variable.
app.secret_key = "dev-secret-key-change-me"


@app.route("/")
def index():
    """
    Home Page Route
    ----------------
    Fetches all employees from the database and renders them
    in a Bootstrap table.
    """
    employees = database.get_all_employees()
    return render_template("index.html", employees=employees)


@app.route("/add", methods=["GET", "POST"])
def add():
    """
    Add Employee Route
    -------------------
    GET  -> Show the "Add Employee" form.
    POST -> Read form data, validate it, save it to MySQL,
            then redirect back to the Home page.
    """
    if request.method == "POST":
        # Read form fields submitted by the user
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        department = request.form.get("department", "").strip()
        salary = request.form.get("salary", "").strip()

        # ------------------------------------------------------
        # Basic server-side validation
        # ------------------------------------------------------
        if not name or not email or not department or not salary:
            flash("All fields are required.", "danger")
            return redirect(url_for("add"))

        try:
            salary_value = float(salary)
        except ValueError:
            flash("Salary must be a valid number.", "danger")
            return redirect(url_for("add"))

        # Save the new employee to the database
        success = database.add_employee(name, email, department, salary_value)

        if success:
            flash("Employee added successfully!", "success")
        else:
            flash("Something went wrong while adding the employee.", "danger")

        return redirect(url_for("index"))

    # GET request -> just show the empty form
    return render_template("add.html")


@app.route("/edit/<int:employee_id>", methods=["GET", "POST"])
def edit(employee_id):
    """
    Edit Employee Route
    --------------------
    GET  -> Fetch the existing employee and pre-fill the form.
    POST -> Read updated form data, update MySQL, then redirect
            back to the Home page.
    """
    if request.method == "POST":
        # Read updated form fields
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        department = request.form.get("department", "").strip()
        salary = request.form.get("salary", "").strip()

        if not name or not email or not department or not salary:
            flash("All fields are required.", "danger")
            return redirect(url_for("edit", employee_id=employee_id))

        try:
            salary_value = float(salary)
        except ValueError:
            flash("Salary must be a valid number.", "danger")
            return redirect(url_for("edit", employee_id=employee_id))

        success = database.update_employee(
            employee_id, name, email, department, salary_value
        )

        if success:
            flash("Employee updated successfully!", "success")
        else:
            flash("Something went wrong while updating the employee.", "danger")

        return redirect(url_for("index"))

    # GET request -> fetch existing employee details to pre-fill the form
    employee = database.get_employee_by_id(employee_id)

    if employee is None:
        flash("Employee not found.", "danger")
        return redirect(url_for("index"))

    return render_template("edit.html", employee=employee)


@app.route("/delete/<int:employee_id>")
def delete(employee_id):
    """
    Delete Employee Route
    ----------------------
    Deletes the employee with the given ID, then redirects
    back to the Home page.
    """
    success = database.delete_employee(employee_id)

    if success:
        flash("Employee deleted successfully!", "success")
    else:
        flash("Something went wrong while deleting the employee.", "danger")

    return redirect(url_for("index"))


if __name__ == "__main__":
    # ----------------------------------------------------------
    # host="0.0.0.0" makes Flask listen on all network
    # interfaces, which is required so the app is reachable
    # from outside the Public EC2 instance (via its Public IP).
    # ----------------------------------------------------------
    app.run(host="0.0.0.0", port=5000, debug=True)
