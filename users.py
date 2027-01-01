# authenticate login
# read all users
# read one user
# create new user
# update user (name / email)
# delete user

# NewUserLog is an internal table for logging new users, not exposed to the frontend. It is populated by a trigger when a new user is created.

from flask import abort

import requests
from config import db
from models import Profile, Setting, User, User_schema, Users_schema, UserSettings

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


# For admin-only endpoints
# simple, uses user-inputted user id. Real-world apps would use authorization tokens.
def check_admin(current_userid):
    current_user = User.query.get(current_userid) # gets matching user from database

    if current_user is None:
        abort(404, f"User {current_userid} not found")  # returns 404 error if user not found
    if current_user.Role == "admin": # checks if user in database contains admin role
        return True, 200
    else: abort(403, "Admin role required")  # returns 403 error if user is not an admin

# this is not how normal owner-or-adin works but it allows me to demonstrate the function
def owneroradmin(current_userid, target_userid): # current is the user making the request, target is the user whose data is being accessed
    current_user = User.query.get(current_userid) 

    if current_user is None:
        abort(404, f"User {current_userid} not found")  
    if current_user.Role == "admin" or current_user.UserId == target_userid: # checks if user in database contains admin role or is the owner of the data being accessed
        return True, 200
    else: abort(403, "Admin role or owner required") 


def get_all_users(current_userid):
    check_admin(current_userid)  # check if current user is admin, abort if not

    users = User.query.all()
    return Users_schema.dump(users)  # returns list of all users in JSON format


def get_user_by_id(current_userid, user_id):
    owneroradmin(current_userid, user_id)  # check if current user is admin or owner of the data being accessed, abort if not
    user = User.query.get(user_id) # query.get searches for the primary key (user id) and returns the user object if found, else None
    if user:
        return User_schema.dump(user), 200
    else: 
        abort (404, f"User {user_id} not found")  # returns 404 error if user not found


def create_user(createuser_data): 
    username = createuser_data.get("Username")
    password = createuser_data.get("Password")

    if not (username and password): 
        abort(400, "Both username and password are required")
    # required password is enforced by swagger but not stored in the database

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
        abort(409, f"Username {username} already in use")  # returns 409 error if user with same username already exists


def update_user(current_userid, user_id, user_data): # update user data (username / email)
    # this allows users to change their email. However, if the email is changed, the authenticator won't work because you can't change the email in the authenticator. This is a limitation of the authenticator, not the API.
    # also doesnt enforce password change because this isnt enforced in the authenticator. would be included in real-world apps.
    
    owneroradmin(current_userid, user_id) 

    existing_user = User.query.get(user_id) 
    if existing_user is None: abort(404, f"User {user_id} not found")  # returns 404 error if user not found

    if "Username" in user_data:
        existing_username = User.query.filter_by(Username=user_data.get("Username")).first()
        if existing_username and existing_username.UserId != user_id: abort(409, f"Username {user_data.get('Username')} already in use")
        # checks to see if the new username is already in use by another user, not the current user. If it is, abort with 409 error. If not, continue with update.

    maintain_role = {**user_data, "Role": existing_user.Role}  # maintain the existing role, ensure it can't be changed through API
    updated_user = User_schema.load(
        maintain_role, 
        instance=existing_user, 
        session=db.session,  # load user data into exising user model
        partial=True
    )
    db.session.commit()  # commit changes to database
    return User_schema.dump(updated_user), 200

def delete_user(current_userid, user_id):
    owneroradmin(current_userid, user_id)  # check if current user is admin or owner of the data being accessed, abort if not
    existing_user = User.query.get(user_id) 

    if existing_user:
        db.session.delete(existing_user) # deleting user deletes profile, settings and trails too
        db.session.commit()
        return {"message": f"User {user_id} has been deleted."}, 200
    else: 
        abort(404, f"User {user_id} not found")  # returns 404 error if user not found