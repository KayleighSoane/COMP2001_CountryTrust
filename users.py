# authenticate login
# read all users
# read one user
# create new user
# update user (name / email)
# delete user

from functools import partial

from flask import abort

import requests
from config import db
from models import Profile, Setting, User, User_schema, UserSettings, Users_schema

auth_url = "https://web.socem.plymouth.ac.uk/COMP2001/auth/api/users"

def login(auth_data): # Unpacks JSON body (retrieved from data inputted on login screen) including email and password into separate variables to be passed into authenticator function.
    user = authenticate_user(auth_data["Email"], auth_data["Password"])
    if (user is None):
        abort(401, "Invalid email or password")
    return User_schema.dump(user), 200  # returns user data in JSON format if authentication is successful so that it can be displayed on the frontend.

def authenticate_user(email, password):
    response = requests.post(
        auth_url,
        json={"email": email, "password": password},
    )

    if response.status_code == 200:
        try:
            json_response = response.json()
            print("Authentication successful:", json_response)
            return User.query.filter_by(Email=email).one_or_none()  # links credentials to existing user by email, returns user object if found, else None
        except requests.JSONDecodeError: # catch JSON decode error if response is not valid JSON
            print("Response is not valid JSON. Response text:\n", response.text)

    else: # if authentication fails, print status code and response text for debugging
        print("Authentication failed with status code:", response.status_code) 
        print("Response text:", response.text)
        return None


def get_all_users():
    users = User.query.all()
    return Users_schema.dump(users)  # returns list of all users in JSON format


# used to get a a single user's data
def get_user_by_id(user_id):
    user = User.query.filter(User.UserId == user_id).one_or_none()  # returns user object if found, else None
    if user:
        return User_schema.dump(user), 200
    else: 
        abort (404, f"Person with id {user_id} not found")  # returns 404 error if user not found


def create_user(user_data): # user_data will have username, role and possible email. passowrd won't be passed here as it isn't stored and is handled through the authentication API.
# create default settings and a profile page
    username = user_data.get("Username")
    if not (username): abort(400, "Username is required")  # returns 400 error if username is not provided and stops function from continuing

    existing_user = User.query.filter_by(Username=username).first()  # check if user with same username already exists
    if existing_user is None:
        user_data = {**user_data, "Role": "user"} # role is user by default. admin roles can be set manually in the database.
        new_user = User_schema.load(user_data, session=db.session)  # load user data into User model
        new_user.profile = Profile()  # creates empty profile with profile id and user id linked to new user. Other fields are null by default.
        settings = Setting.query.all()  # use data from settings table to populate usersettings table with default values for new user
        new_user.usersettings = [
            UserSettings(
                SettingId=setting.SettingId, # user id is set automatically
                SettingChoice=setting.DefaultValue  
            )
            for setting in settings # iterate through all settings and create a UserSettings object for each setting with the default value
        ]
        db.session.add(new_user)
        db.session.commit()
        return User_schema.dump(new_user), 201  # returns newly created user in JSON format
    else:
        abort(409, f"User with username {username} already exists")  # returns 409 error if user with same username already exists

# do i need to worry about adding new user credentials to the authenticator API?


def update_user(user_id, user_data): # update user data (username / email)
    existing_user = User.query.filter(User.UserId == user_id).one_or_none()  # returns user object if found, else None

    if existing_user:
        update_role = {**user_data, "Role": existing_user.Role}  # maintain the existing role, ensure it can't be changed through API
        updated_user = User_schema.load(update_role, instance=existing_user, session=db.session)  # load user data into exising user model
        db.session.merge(updated_user)  # merge changes into existing user object
        db.session.commit()  # commit changes to database
        return User_schema.dump(updated_user), 200
    else :
        abort(404, f"User with id {user_id} not found")  # returns 404 error if user not found


def delete_user(user_id):
    existing_user = User.query.filter(User.UserId == user_id).one_or_none()  # returns user object if found, else None

    if existing_user:
        db.session.delete(existing_user) # deleting user deletes profile, settings and trails too
        db.session.commit()
        return {"message": f"User with id {user_id} has been deleted."}, 200
    else: 
        abort(404, f"User with id {user_id} not found")  # returns 404 error if user not found