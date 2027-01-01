# read all profiles
# read one profile (by profile id)
# read a user's public profile (view) - user id, username, location, bio, trails
# update any profile field (by profile id)

# DON'T need create - created automatically when user is created
# DONT delete profile

from sqlalchemy import text
from flask import abort

from config import db
from models import Profile, User, Profile_schema, User
from users import owneroradmin

def get_userprofile(current_userid, user_id): # not visible to public, contains private data (weight, dob)
    owneroradmin(current_userid, user_id)  # check if current user is admin or owner of the data being accessed, abort if not
    profile = Profile.query.filter_by(UserId=user_id).first()
    if profile:
        return Profile_schema.dump(profile), 200
    else:
        abort(404, f"User {user_id} not found")



def update_userprofile(current_userid, user_id, profile_data):
    owneroradmin(current_userid, user_id)  # check if current user is admin or owner of the data being accessed, abort if not
    existing_profile = Profile.query.filter_by(UserId=user_id).first() # returns profile object if found, else None

    if existing_profile:
        updated_profile = Profile_schema.load(profile_data, instance=existing_profile, session=db.session)  # load profile data into exising profile model
        db.session.merge(updated_profile)  # merge changes into existing profile object
        db.session.commit()  # commit changes to database
        return Profile_schema.dump(updated_profile), 200
    else :
        abort(404, f"User {user_id} not found")  # returns 404 error if user not found


def get_public_profile(user_id): # no useroradmin check, any user can view any public profile
    user = User.query.get(user_id)
    if (user is None):
        abort(404, f"User {user_id} not found")  # returns 404 error if user not found
    query = text("SELECT * FROM CW2.vw_PublicProfile WHERE UserId = :user_id") # parameterized
    result = db.session.execute(query, {'user_id': user_id}).mappings().one_or_none() 
    if result:
        return dict(result), 200
    else:
        abort(404, f"Public profile for user {user_id} not found")  # returns 404 error if public profile not found