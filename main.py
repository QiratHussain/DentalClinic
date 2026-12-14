from flask import Flask, render_template, redirect, url_for, request


# -------------------------------- CONFIG --------------------------------
app= Flask(__name__)

# -------------------------------- ROUTES --------------------------------
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/extraction")
def extraction():
    return render_template("extraction.html")

@app.route("/orthodontics")
def orthodontics():
    return render_template("orthodontics.html")

@app.route("/whitening")
def whitening():
    return render_template("whitening.html")

@app.route("/ext_booking")
def ext_booking():
    return render_template("ext_booking.html")

@app.route("/ortho_booking")
def ortho_booking():
    return render_template("ext_booking.html")

@app.route("/whi_booking")
def whi_booking():
    return render_template("ext_booking.html")

@app.route("/submit", methods=["POST"])
def submit():
    name = request.form["name"]
    email = request.form["email"]
    day = request.form["day"]
    time = request.form["time"]
    # save/process here
    return redirect(url_for("home"))

# ----------------------------------------------------------------------------------------------
if __name__=="__main__":
    app.run(debug=True)


# TODO: 3. service pages with doctor's info and service info
# TODO: 4. book appointment button on service page 
# TODO: 5. book button checks google calendar for available hours
# TODO: 6. available hours rendered in appointment form 
# TODO: 7. submitting form adds appointment in db
# TODO: 8. patient get reminder 30 min before appointment
# TODO: 9. submission leads to thank you
