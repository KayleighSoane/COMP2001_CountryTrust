from flask import render_template
import config
from models import NewUserLog, Setting, Trail, User

app = config.connex_app
app.app_api(config.basedir / "swagger.yml")

@app.route("/")
def home():
    users = User.query_all()
    trails = Trail.query_all()
    settings = Setting.query_all()
    newuserlog = NewUserLog.query_all()
    return render_template("home.html", users=users, trails=trails, settings=settings, newuserlog=newuserlog) # pass the users, trails and settings to the home.html template for display


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)