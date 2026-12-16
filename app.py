
import os
from datetime import timedelta
from functools import wraps

from flask import (
    Flask, render_template, request, jsonify,
    redirect, url_for, session, send_file
)
from werkzeug.security import check_password_hash
from dotenv import load_dotenv

from agent import extract_form_data
from database import init_db, save_response, get_all_responses
from excel_handler import generate_excel

load_dotenv()

app = Flask(__name__, template_folder="template")

app.secret_key = os.getenv("SECRET_KEY", "change-this-development-secret")

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("FLASK_ENV") == "production",
    PERMANENT_SESSION_LIFETIME=timedelta(minutes=30)
)

init_db()


# ---------------- EMPLOYEE ROUTES ----------------

@app.route("/")
def employee_form():
    return render_template("form.html")


@app.route("/extract", methods=["POST"])
def extract():
    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
           return jsonify({"error": "Invalid request data"}), 400

        transcript = str(data.get("transcript") or "").strip()

        if not transcript:
            return jsonify({"error": "Transcript is empty"}), 400

        result = extract_form_data(transcript)

        return jsonify({
            "success": True,
            "data": result.model_dump()
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/submit", methods=["POST"])
def submit():
    try:
        data = request.get_json()

        if not data:
            return jsonify({"error": "No form data received"}), 400

        required_fields = [
            "name", "sapId", "bottel_neck",
            "core_issue", "occurrence", "workaround"
        ]

        for field in required_fields:
            if not str(data.get(field) or "").strip():
                return jsonify({
                    "error": f"Please complete {field}"
                }), 400

        hours = data.get("time_saved_hours")

        if hours not in (None, ""):
            try:
                hours = float(hours)
                if hours < 0:
                    raise ValueError()
            except (ValueError, TypeError):
                return jsonify({
                    "error": "Enter valid non-negative hours"
                }), 400

        data["time_saved_hours"] = hours

        save_response(data)

        return jsonify({
            "success": True,
            "message": "Your response has been submitted successfully!"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------- ADMIN AUTHENTICATION ----------------

def login_required(route_function):
    @wraps(route_function)
    def wrapper(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login"))

        return route_function(*args, **kwargs)

    return wrapper


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    if session.get("admin_logged_in"):
        return redirect(url_for("admin_dashboard"))

    error = None

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        admin_username = os.getenv("ADMIN_USERNAME", "")
        password_hash = os.getenv("ADMIN_PASSWORD", "")

        if (
            admin_username
            and password_hash
            and username == admin_username
            and check_password_hash(password_hash, password)
        ):
            session.clear()
            session["admin_logged_in"] = True
            session.permanent = True

            return redirect(url_for("admin_dashboard"))

        error = "Invalid username or password"

    return render_template("admin_login.html", error=error)


@app.route("/admin/logout")
@login_required
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))


# ---------------- ADMIN DASHBOARD ----------------

@app.route("/admin")
@login_required
def admin_dashboard():

    responses = get_all_responses()

    search = request.args.get("search", "").strip().lower()

    if search:
        responses = [
            response for response in responses
            if search in str(response["name"]).lower()
            or search in str(response["sap_id"]).lower()
        ]

    return render_template(
        "admin_dashboard.html",
        responses=responses,
        search=search
    )


# ---------------- EXCEL EXPORT ----------------

@app.route("/admin/export")
@login_required
def export_excel():

    responses = get_all_responses()
    excel_file = generate_excel(responses)

    return send_file(
        excel_file,
        as_attachment=True,
        download_name="WTFix_Employee_Responses.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


if __name__ == "__main__":
    app.run(debug=True)
