from flask import Flask, render_template, request, session, redirect, jsonify
import database
from firebase_admin import auth as firebase_auth

app = Flask(__name__)
app.secret_key = "fundbee_super_secret_2026"


# ================= HOME =================

@app.route("/")
def home():
    return render_template("index.html")


# ================= AUTH =================

@app.route("/auth", methods=["GET", "POST"])
def auth():
    # GET: go to unified login page
    if request.method == "GET":
        return redirect("/login")

    # POST: email/password handled client-side via Firebase JS
    # This route is kept for any server-side form fallback
    return redirect("/login")


@app.route("/auth/callback", methods=["POST"])
def auth_callback():
    """Receives Firebase ID token from frontend, verifies it, sets Flask session."""
    data = request.get_json()
    id_token = data.get("id_token")

    if not id_token:
        return jsonify({"success": False, "error": "No token provided"}), 400

    try:
        decoded = firebase_auth.verify_id_token(id_token)
        email = decoded.get("email")
        uid = decoded.get("uid")

        session["user"] = email
        session["uid"] = uid
        return jsonify({"success": True})

    except firebase_auth.ExpiredIdTokenError:
        return jsonify({"success": False, "error": "Session expired. Please sign in again."}), 401
    except firebase_auth.InvalidIdTokenError:
        return jsonify({"success": False, "error": "Invalid token. Please sign in again."}), 401
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/login")
def login():
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ================= PAN + AADHAR =================

@app.route("/verify", methods=["GET", "POST"])
def verify():
    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":
        pan = request.form["pan"]
        aadhaar = request.form["aadhaar"]

        if len(pan) == 10 and len(aadhaar) == 12:
            return redirect("/loan-details")

        return render_template("verify.html", error="Invalid PAN or Aadhaar")

    return render_template("verify.html")


# ================= LOAN DETAILS =================

@app.route("/loan-details", methods=["GET", "POST"])
def loan_details():
    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":
        amount = request.form["amount"]
        employee = request.form["employee"]

        session["amount"] = amount
        session["employee"] = employee

        return redirect("/bank-details")

    return render_template("loan_details.html")


# ================= BANK DETAILS =================

@app.route("/bank-details", methods=["GET", "POST"])
def bank_details():
    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":
        account = request.form["account"]
        ifsc = request.form["ifsc"]

        session["account"] = account

        return redirect("/repayment")

    return render_template("bank_details.html")


# ================= REPAYMENT =================

@app.route("/repayment")
def repayment():
    if "user" not in session:
        return redirect("/login")

    if "amount" not in session or "tenure" not in session:
        return render_template("repayment.html", no_loan=True)

    amount = int(session.get("amount"))
    tenure = int(session.get("tenure"))

    interest_rate = 10
    monthly_rate = interest_rate / 12 / 100

    emi = int((amount * monthly_rate * (1 + monthly_rate)**tenure) / ((1 + monthly_rate)**tenure - 1))

    balance = amount
    schedule = []

    for i in range(1, tenure + 1):
        interest = int(balance * monthly_rate)
        principal = emi - interest
        balance -= principal

        schedule.append({
            "month": i,
            "emi": emi,
            "principal": principal,
            "interest": interest,
            "balance": max(balance, 0)
        })

    return render_template("repayment.html", schedule=schedule, emi=emi)


# ================= SUCCESS =================

@app.route("/success")
def success():
    if "user" not in session:
        return redirect("/login")

    amount = session.get("amount")
    tenure = session.get("tenure")

    return render_template("success.html", amount=amount, tenure=tenure)


# ================= OTHER PAGES =================

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/loans")
def loans():
    return render_template("loan.html")

@app.route('/personal-loan')
def personal_loan():
    return render_template('personal_loan.html')

@app.route("/education-loan")
def education_loan():
    return render_template("education_loan.html")

@app.route("/business-loan")
def business_loan():
    return render_template("business_loan.html")

@app.route("/two-wheeler-loan")
def two_wheeler_loan():
    return render_template("two_wheeler_loan.html")

@app.route("/calculator/<loan_type>")
def calculator(loan_type):
    return render_template("calculator.html", loan=loan_type)

@app.route("/calculator/personal")
def personal_calculator():
    return render_template("personal_calculator.html")

@app.route("/calculator/education")
def education_calculator():
    return render_template("education_calculator.html")

@app.route("/calculator/business")
def business_calculator():
    return render_template("business_calculator.html")

@app.route("/calculator/two-wheeler")
def twowheeler_calculator():
    return render_template("twowheeler_calculator.html")


# ================= RUN APP =================

if __name__ == "__main__":
    app.run(debug=True, port=5001)