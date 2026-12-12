from config import db, app
from models import User, Setting, Trail, Profile, UserSettings, UserTrails

# predefined sample data
USER_DATA = [ # all user data in one dictionary, with related data from other tables included as nested dictionaries/lists
    {
        "userid": 1,
        "username": "Grace Hopper",
        "email": "grace@plymouth.ac.uk",
        "role": "user",
        "profile": [
            {
                "location": "New York, USA",
                "bio": "Creator of the theoretical framework for the first compiler and a pioneer in computer programming.",
                "weight": 55.0, # measured in kilograms
                "height": 1.65, # measured in metres
                "dob": "1906-12-09"
            }
        ],
        "usersettings": [
            { "settingname": "Theme", "settingchoice": "Dark" },
            { "settingname": "Language", "settingchoice": "English" },
            { "settingname": "Notifications", "settingchoice": "Enabled" },
            { "settingname": "Email Preferences", "settingchoice": "Disabled" }
        ],
        "usertrails": [
            { "trailname": "Saltram House" }, # use trail names instead of id since ids are auto-incremented and may change. table will still only store user id and trail id, but code below uses trail name to get the id
            { "trailname": "Plymbridge Woods" }
        ],
    },
    {
        "userid": 2,
        "username": "Tim Berners-Lee",
        "email": "tim@plymouth.ac.uk",
        "role": "user",
        "profile": [
            {
                "location": "London, UK",
                "bio": "Invented the World Wide Web, HTML, URL and HTTP.",
                "weight": None,
                "height": None,
                "dob": "1955-06-08"
            }
        ],
        "usersettings": [
            { "settingname": "Theme", "settingchoice": "Dark"  },
            { "settingname": "Language", "settingchoice": "English" },
            { "settingname": "Notifications", "settingchoice": "Disabled" },
            { "settingname": "Email Preferences", "settingchoice": "Disabled" }
        ],
        "usertrails": [
            { "trailname": "Burrator Reservoir" } 
        ]
    },
    {
        "userid": 3,
        "username": "Ada Lovelace",
        "email": "ada@plymouth.ac.uk",
        "role": "user",
        "profile": [
            {
                "location": None,
                "bio": None,
                "weight": None,
                "height": None,
                "dob": None
            }
        ],
        "usersettings": [
            { "settingname": "Theme", "settingchoice": "Light" },
            { "settingname": "Language", "settingchoice": "English" },
            { "settingname": "Notifications", "settingchoice": "Enabled" },
            { "settingname": "Email Preferences", "settingchoice": "Enabled" }
        ],
        "usertrails": [
            { "trailname": "Mount Edgcumbe" }
        ],
    }
]

SETTINGS_DATA = [
    { "settingname": "Theme", "defaultvalue": "Light" }, # setting id is auto incremented, so don't need to specify
    { "settingname": "Language", "defaultvalue": "English" },
    { "settingname": "Notifications", "defaultvalue": "Enabled" },
    { "settingname": "Email Preferences", "defaultvalue": "Subscribed" }
]

TRAILS_DATA = [
    { "trailname": "Saltram House" }, #trailid is auto incremented, so don't need to specify
    { "trailname": "Mount Edgcumbe" },
    { "trailname": "Plymbridge Woods" },
    { "trailname": "Burrator Reservoir" }
]


# Create tables from pre-defined data above. New users & user CRUD commands are created in user.py
with app.app_context():
    db.drop_all() # won't drop every table in the database, only ones that exist that are defined in models.py.
    db.create_all() # when run, this will drop all existing tables and create new ones

    for data in SETTINGS_DATA:
        seed_setting = Setting(
            SettingName=data["settingname"],
            DefaultValue=data["defaultvalue"]
        )
        db.session.add(seed_setting)
        db.session.flush()


    for data in TRAILS_DATA:
        seed_trail = Trail(
            TrailName=data["trailname"]
        )
        db.session.add(seed_trail)
        db.session.flush()  # flush to get the new trail's ID for related tables


    for data in USER_DATA:
        seed_user = User(
            Username=data["username"],
            Email=data["email"],
            Role=data["role"]
        )
        db.session.add(seed_user)
        db.session.flush()  # flush to get the new user's ID for usersettings and usertrails

        for profile in data["profile"]:
            seed_profile = Profile( # create a new profile object for the user
                UserId=seed_user.UserId, # gets user id from user object
                Location=profile["location"],
                Bio=profile["bio"],
                Weight=profile["weight"],
                Height=profile["height"],
                DOB=profile["dob"]
            )
            db.session.add(seed_profile)

        for setting_data in data["usersettings"]: # for the predefined JSON, look through the usersettings list and add each setting to the UserSettings table
            setting_row = db.session.execute(
                db.select(Setting).where( # find the setting from the master settings table whose name matches the user's setting name and get the id 
                    Setting.SettingName == setting_data["settingname"]
                )                
            ).scalar_one() # get the first result of the query, which is the setting object
            db.session.add(UserSettings(
                UserId=seed_user.UserId,
                SettingId=setting_row.SettingId, # get the setting id from the master settings table
                SettingChoice=setting_data["settingchoice"] # sets the user's choice from the predefined JSON
            ))

        for trail_data in data["usertrails"]:
            trail_row = db.session.execute(
                db.select(Trail).where( # find the trail where the name matches the user's trail name in the predefined JSON
                    Trail.TrailName == trail_data["trailname"]
                )
            ).scalar_one()
            db.session.add(UserTrails(
                UserId=seed_user.UserId, # gets user id from user object
                TrailId=trail_row.TrailId # gets trail id from the master trails table
            ))

    db.session.commit() # commit all changes to the database