from flask import render_template
import config
from models import NewUserLog, Setting, Trail, User

app = config.connex_app
app.add_api(config.basedir / "swagger.yml")

@app.route("/")
def home():
    users = User.query.order_by(User.UserId).all()
    trails = Trail.query.order_by(Trail.TrailId).all()
    settings = Setting.query.order_by(Setting.SettingId).all()
    newuserlog = NewUserLog.query.order_by(NewUserLog.LogId).all()
    return render_template("home.html", users=users, trails=trails, settings=settings, newuserlog=newuserlog) # pass the users, trails and settings to the home.html template for display

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)