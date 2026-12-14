"""Application and extension setup."""
import os

from flask import Flask
from flask_bcrypt import Bcrypt
from flask_migrate import Migrate
from flask_restful import Api
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config.update(
    # Set SECRET_KEY in the environment outside local development.
    SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-secret-key"),
    SQLALCHEMY_DATABASE_URI=os.environ.get("DATABASE_URI", "sqlite:///app.db"),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)

db = SQLAlchemy(app)
migrate = Migrate(app, db)
bcrypt = Bcrypt(app)
api = Api(app)
