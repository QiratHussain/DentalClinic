from flask import Flask, render_template, redirect, url_for

app= Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

if __name__=="__main__":
    app.run(debug=True)

# TODO: 1. homepage with header: FAQ, About, Contact sections 
# TODO: 2. services sections on homepage
# TODO: 3. service pages with doctor's info and service info
# TODO: 4. book appointment button on service page 
# TODO: 5. book button checks google calendar for available hours
# TODO: 6. available hours rendered in appointment form 
# TODO: 7. submitting form adds appointment in db
# TODO: 8. patient get reminder 30 min before appointment
# TODO: 9. submission leads to thank you
