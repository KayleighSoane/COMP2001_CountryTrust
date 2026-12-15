# trails table only exists to allow usertrails trail id to be a foreign key. Trails are not part of userservice. 
# DO NOT NEED TO CREATE TRAIL CRUD COMMANDS.
# There will not be any endpoints for trails table in swagger.

# UserTrails table:
# read all user's trails (by user id)
# read one saved trail (by user id and trail id)
# add trail to a user's trails (by user id)
# remove trail from a user's trails (by user id)