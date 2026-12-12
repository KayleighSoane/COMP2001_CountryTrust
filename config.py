# Configuration for the Flask application, connectes to coursework database

import pathlib
import connexion
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow # Marshmallow is a library for converting complex data types, such as objects, to and from native Python data types. It is often used for serializing and deserializing data in web applications.
# make sure flask, connexion and marshmallow are installed in virtual environment

basedir = pathlib.Path(__file__).parent.resolve() # Get the absolute path of the directory containing this file
connex_app = connexion.App(__name__, specification_dir=basedir) # Create a Connexion application instance with the current module name and the specification directory set to the base directory

app = connex_app.app # Get the underlying Flask application instance from the Connexion app
app.config["SQLALCHEMY_DATABASE_URI"] = (
    "mssql+pyodbc:///?odbc_connect="
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=dist-6-505.uopnet.plymouth.ac.uk;"
    "DATABASE=COMP2001_KSoane;"
    "UID=KSoane;"
    "PWD=GpeE441;"
    "TrustServerCertificate=yes;"
    "Encrypt=yes;"
    # define the connection string for the server
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
ma = Marshmallow(app)