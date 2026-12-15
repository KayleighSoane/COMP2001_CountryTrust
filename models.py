from datetime import datetime

from marshmallow_sqlalchemy import fields
import pytz

from config import db, ma


# need views and triggers - vw_PublicProfile = from user and profile: userid, username, location, bio
#                           trg_LogNewUser = when new user added, insert fields from user table into newuserlog table, with timestamp of creation.

class Profile(db.Model):
    __tablename__ = "Profiles"
    __table_args__ = {"schema": "CW2"}

    ProfileId = db.Column(db.Integer, primary_key=True, autoincrement=True)
    UserId = db.Column(db.Integer, db.ForeignKey("CW2.Users.UserId"), nullable=False, unique=True)  # one-to-one relationship with user table, so user id is unique in profile table
    Location = db.Column(db.String(100), nullable=True)
    Bio = db.Column(db.String(500), nullable=True)
    Weight = db.Column(db.Float, nullable=True)
    Height = db.Column(db.Float, nullable=True)
    DOB = db.Column(db.Date, nullable=True)


class UserSettings(db.Model):
    __tablename__ = "UserSettings"
    __table_args__ = {"schema": "CW2"} 

    UserId = db.Column(db.Integer, db.ForeignKey("CW2.Users.UserId"), primary_key=True)
    SettingId = db.Column(db.Integer, db.ForeignKey("CW2.Settings.SettingId"), primary_key=True)     # userid, settingid are both primary keys for settingschoice, composite key.
    SettingChoice = db.Column(db.String(50), nullable=False)


class UserTrails(db.Model):  
    __tablename__ = "UserTrails"
    __table_args__ = {"schema": "CW2"}

    UserId = db.Column(db.Integer, db.ForeignKey("CW2.Users.UserId"), primary_key=True)
    TrailId = db.Column(db.Integer, db.ForeignKey("CW2.Trails.TrailId"), primary_key=True)  # composite key - multiple users can save the same trail, one user can save multiple trails, a trail can't be saved twice by the same user.


# NewUserLog will not have a swagger endpoint as it is an internal audit record not part of the API.
class NewUserLog(db.Model): # logged when a new user is created, to keep track of when and who created the account. Required for trigger
    __tablename__ = "NewUserLog"
    __table_args__ = {"schema": "CW2"}

    LogId = db.Column(db.Integer, primary_key=True, autoincrement=True)
    UserId = db.Column(db.Integer, db.ForeignKey("CW2.Users.UserId"), nullable=False)
    Username = db.Column(db.String(50), nullable=False)
    CreatedAt = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: pytz.utc.localize(datetime.utcnow()))  # set default to current UTC time


# clases above user are dependent on user table, so user table must be defined last. Otherwise, the foreign key references will not work correctly.
class User(db.Model):
    __tablename__ = "Users"
    __table_args__ = {"schema": "CW2"}

    UserId = db.Column(db.Integer, primary_key=True, autoincrement=True)
    Username = db.Column(db.String(50), unique=True, nullable=False)
    Email = db.Column(db.String(100), unique=True, nullable=True) # set to true so can create user with only username
    Role = db.Column(db.String(50), nullable=False)
    # since API authorizes credentials, don't have to store password. more secure.
    profile = db.relationship( 
        Profile,
        backref="user",
        uselist=False, # means each user can only have one profile each.
        cascade="all, delete-orphan", # when user deleted, profile deleted.
        single_parent=True, 
    )
    usersettings = db.relationship(
        UserSettings,
        backref="user",
        cascade="all, delete-orphan", # when user deleted, settings deleted.
    )
    usertrails = db.relationship(
        UserTrails,
        backref="user",
        cascade="all, delete-orphan", # when user deleted, trails deleted.
    )


class Setting(db.Model):
    __tablename__ = "Settings"
    __table_args__ = {"schema": "CW2"}

    SettingId = db.Column(db.Integer, primary_key=True, autoincrement=True)
    SettingName = db.Column(db.String(100), unique=True, nullable=False)
    DefaultValue = db.Column(db.String(50), nullable=False)
    # can explain how in real applications, would need to store all potential settings choices. But not for this coursework as that isn't the focus.
    # e.g privacy = public, private, friends only. But for this coursework, just need to store the default value and allow user to change it to any string value they want.


class Trail(db.Model):
    __tablename__ = "Trails"
    __table_args__ = {"schema": "CW2"}

    TrailId = db.Column(db.Integer, primary_key=True, autoincrement=True)
    TrailName = db.Column(db.String(100), unique=True, nullable=False)


#####
# create schemas for the models to serialize and deserialize data using Marshmallow

class ProfileSchema(ma.SQLAlchemyAutoSchema):
    class Meta: # meta class defines metadata - information about the model and how it should be serialized
        model = Profile
        load_instance = True
        sqla_session = db.session # tells marshmallow to use this current database connection when loading data
        include_fk = True  # shows foreign keys in JSON outputs

class UserSettingsSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = UserSettings
        load_instance = True
        sqla_session = db.session
        include_fk = True

class UserTrailsSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = UserTrails
        load_instance = True
        sqla_session = db.session
        include_fk = True

class NewUserLogSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = NewUserLog
        load_instance = True
        sqla_session = db.session
        include_fk = True

class UserSchema(ma.SQLAlchemyAutoSchema):
    usersettings = fields.Nested(UserSettingsSchema, many=True)  # include user's settings in user JSON output
    usertrails = fields.Nested(UserTrailsSchema, many=True)  # include user's trails in user JSON output
    profile = fields.Nested(ProfileSchema)  # include user's profile in user JSON output
    class Meta:
        model = User
        load_instance = True
        sqla_session = db.session
        include_relationships = True # when user JSON data shown, includes all related data from other tables, such as profile, settings, trails, etc.

class SettingSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Setting
        load_instance = True
        sqla_session = db.session

class TrailSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Trail
        load_instance = True
        sqla_session = db.session 

# create instances of the schemas to use for serialization and deserialization
Profile_schema = ProfileSchema() 
UserSettings_schema = UserSettingsSchema()
UserTrails_schema = UserTrailsSchema()
NewUserLog_schema = NewUserLogSchema()
User_schema = UserSchema()
Users_schema = UserSchema(many=True)  # used for read_all
Setting_schema = SettingSchema()
Settings_schema = SettingSchema(many=True) 
Trail_schema = TrailSchema()
Trails_schema = TrailSchema(many=True)  
