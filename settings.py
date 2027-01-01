# Settings table:
# read all settings
# read one setting (by setting id)
# create new setting (+ add default value to all users' settings profiles) - admin only
# update setting name / description + update setting in all users' settings profiles DO NOT CHANGE SETTINGCHOICE - admin only
# delete setting - admin only

# UserSettings table:
# read all settings for a user
# Update setting choice

from flask import abort

from users import check_admin
from config import db
from models import Setting, Setting_schema, Settings_schema, UserSettings, User, UserSettings_schema
from users import owneroradmin


def get_all_settings(current_userid):
    check_admin(current_userid)  # admin only. users should see all settings in their own tables

    settings = Setting.query.all()
    return Settings_schema.dump(settings)  # returns list of all settings in JSON format



def get_setting_by_id(setting_id, current_userid):
    check_admin(current_userid)  # admin only

    setting = Setting.query.get(setting_id)
    if setting:
        return Settings_schema.dump(setting), 200
    else:
        abort(404, f"Setting {setting_id} not found")  # returns 404 error if setting not found



def create_setting(current_userid, setting_data):
    check_admin(current_userid)  # check if current user is admin, abort if not

    setting_name = setting_data.get("SettingName")
    default_value = setting_data.get("DefaultValue")
    if not (setting_name and default_value): abort(400, "Setting name and default value are required")  # returns 400 error if setting name or default value is not provided and stops function from continuing

    existing_setting = Setting.query.filter_by(SettingName=setting_name).first()  # check if setting with same name already exists
    if existing_setting is None:
        new_setting = Setting_schema.load(setting_data, session=db.session)  # load setting data into Setting model
        db.session.add(new_setting)
        db.session.flush()  # flush the session to assigns new settings ids
        users = User.query.all()  # get all users to add new one setting each with default value to each user's profile
        for us in users:
            db.session.add(UserSettings(
                UserId=us.UserId,
                SettingId=new_setting.SettingId,
                SettingChoice=default_value
            ))
        db.session.commit()
        return Setting_schema.dump(new_setting), 201  # returns newly created setting in JSON format
    else:
        abort(409, f"{setting_name} setting already exists")  # returns 409 error if setting with same name already exists


# will not affect usersettings table - settingname and default value aren't stored there
def update_setting(current_userid, setting_id, setting_data):
    check_admin(current_userid)  # check if current user is admin, abort if not
    
    existing_setting = Setting.query.get(setting_id) # returns setting object if found, else None
    if existing_setting:
        updated_setting = Setting_schema.load(setting_data, instance=existing_setting, session=db.session)  # load setting data into exising setting model
        db.session.merge(updated_setting)  # merge changes into existing setting object
        db.session.commit()  # commit changes to database
        return Setting_schema.dump(updated_setting), 200
    else :
        abort(404, f"Setting {setting_id} not found")  # returns 404 error if setting not found



def delete_setting(current_userid, setting_id):
    check_admin(current_userid)  # check if current user is admin, abort if not
    
    existing_setting = Setting.query.get(setting_id)  # returns setting object if found, else None
    if existing_setting:
        usersetting = UserSettings.query.filter_by(SettingId=setting_id).all()  # get all usersettings with this setting id
        for us in usersetting:
            db.session.delete(us)  # delete all usersettings with this setting id
        db.session.delete(existing_setting)
        db.session.commit()
        return {"message": f"Setting {setting_id} has been deleted."}, 200  # returns 200 ok response
    else:
        abort(404, f"Setting {setting_id} not found")  # returns 404 error if setting not found



def get_usersettings(current_userid, user_id):
    owneroradmin(current_userid, user_id)  # check if current user is admin or owner of the data being accessed, abort if not
    user = User.query.get(user_id)
    if user:
        return UserSettings_schema.dump(user.usersettings), 200  # returns list of all usersettings for the user in JSON format
    else:
        abort(404, f"User {user_id} not found")  # returns 404 error if user not found



def update_usersetting(current_userid, user_id, setting_id, setting_choice):
    owneroradmin(current_userid, user_id)  # check if current user is admin or owner of the data being accessed, abort if not
    user = User.query.get(user_id)
    setting = Setting.query.get(setting_id) # check they exist
    if (user and setting): # check that user exists, check that setting exists
        existing_user_setting = UserSettings.query.filter_by(UserId=user_id, SettingId=setting_id).first()  # returns first usersetting object if found, else None.
        if existing_user_setting:
            existing_user_setting.SettingChoice = setting_choice  # update the setting choice
            db.session.commit()  # commit changes to database
            return UserSettings_schema.dump(existing_user_setting), 200
        else:
            abort(404, f"UserSetting with user id {user_id} and setting id {setting_id} not found") 
    elif not user:
        abort(404, f"User {user_id} not found") 
    else:
        abort(404, f"Setting {setting_id} not found")