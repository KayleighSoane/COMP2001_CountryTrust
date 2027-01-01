# trails table only exists to allow usertrails trail id to be a foreign key. Trails are not part of userservice. 
# DO NOT NEED TO CREATE TRAIL CRUD COMMANDS.
# There will not be any endpoints for trails table in swagger.

# UserTrails table:
# read all user's trails (by user id)
# read one saved trail (by user id and trail id) - would be usedful for trailservice to view trail details
# add trail to a user's trails (by user id)
# remove trail from a user's trails (by user id)

from flask import abort

from config import db
from models import Trail, User, UserTrails, UserTrails_schema
from users import owneroradmin

def get_usertrails(current_userid, user_id):
    owneroradmin(current_userid, user_id)  # check if current user is admin or owner of the data being accessed, abort if not
    user = User.query.get(user_id)
    if user:
        usertrails = UserTrails.query.filter_by(UserId=user_id).all()  # get all trails for the user
        return UserTrails_schema.dump(usertrails, many=True), 200 # returns list of all user's trails in JSON format
    else:
        abort(404, f"User {user_id} not found")  # returns 404 error if user not found



def get_usertrail(current_userid, user_id, trail_id):
    owneroradmin(current_userid, user_id)  # check if current user is admin or owner of the data being accessed, abort if not
    user = User.query.get(user_id)
    if user: 
        user_trail = UserTrails.query.filter_by(UserId=user_id, TrailId=trail_id).first()
        if user_trail:
            return UserTrails_schema.dump(user_trail), 200
        else:
            abort(404, f"Trail {trail_id} not found for user {user_id}")  # returns 404 error if trail not found for user
    else:
        abort(404, f"User {user_id} not found")  # returns 404 error if user not found



def add_usertrail(current_userid, user_id, trail_id):
    owneroradmin(current_userid, user_id)  # check if current user is admin or owner of the data being accessed, abort if not
    user = User.query.get(user_id)
    trail = Trail.query.get(trail_id) # checks trail id exists

    if (user and trail): # check if user exists, check if trail exists
        existing_user_trail = UserTrails.query.filter_by(UserId=user_id, TrailId=trail_id).first()
        if existing_user_trail:
            abort(409, f"Trail {trail_id} already saved for user {user_id}")  # returns 409 error if trail already saved for user
        else:
            new_user_trail = UserTrails(UserId=user_id, TrailId=trail_id)
            db.session.add(new_user_trail)
            db.session.commit()
            return UserTrails_schema.dump(new_user_trail), 201  # returns newly created usertrail in JSON format
    elif not user:
        abort(404, f"User {user_id} not found")  # returns 404 error if user not found
    else:
        abort(404, f"Trail {trail_id} not found")  # returns 404 error if trail not found



def delete_usertrail(current_userid, user_id, trail_id):
    owneroradmin(current_userid, user_id)  # check if current user is admin or owner of the data being accessed, abort if not
    user = User.query.get(user_id)  
    if user:
        existing_user_trail = UserTrails.query.filter_by(UserId=user_id, TrailId=trail_id).first()
        if existing_user_trail:
            db.session.delete(existing_user_trail)
            db.session.commit()
            return {"message": f"Trail {trail_id} has been deleted from user {user_id}"}, 200  # returns 200 ok if deletion successful
        else:
            abort(404, f"Trail {trail_id} not found for user with id {user_id}")  # returns 404 error if trail not found for user
    else:
        abort(404, f"User {user_id} not found")  # returns 404 error if user not found