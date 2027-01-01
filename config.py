# Configuration for the Flask application, connectes to coursework database

import pathlib
import connexion
import os
from dotenv import load_dotenv

load_dotenv()  # Load credentials from env

from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow # Marshmallow is a library for converting complex data types, such as objects, to and from native Python data types. It is often used for serializing and deserializing data in web applications.
# make sure flask, connexion and marshmallow are installed in virtual environment

basedir = pathlib.Path(__file__).parent.resolve() # Get the absolute path of the directory containing this file
connex_app = connexion.App(__name__, specification_dir=basedir) # Create a Connexion application instance with the current module name and the specification directory set to the base directory

app = connex_app.app # Get the underlying Flask application instance from the Connexion app
credentials = os.environ["DB_CREDENTIALS"]  # Get the database credentials from the environment variable. os.environ returns error if not found

app.config["SQLALCHEMY_DATABASE_URI"] = credentials
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
ma = Marshmallow(app)