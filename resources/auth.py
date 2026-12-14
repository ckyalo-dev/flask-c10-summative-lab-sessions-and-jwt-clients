"""Session-based signup, login, session check and logout."""
from flask import request, session
from flask_restful import Resource
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

from config import db
from models import User
from schemas import UserSchema, error_list

user_schema = UserSchema()


class Signup(Resource):
    def post(self):
        try:
            data = user_schema.load(request.get_json(silent=True) or {})
        except ValidationError as err:
            return {"errors": error_list(err)}, 422

        user = User(username=data["username"].strip())
        user.set_password(data["password"])
        db.session.add(user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return {"errors": ["username: Already taken."]}, 422

        session["user_id"] = user.id
        return user_schema.dump(user), 201


class Login(Resource):
    def post(self):
        data = request.get_json(silent=True)
        data = data if isinstance(data, dict) else {}
        username, password = data.get("username"), data.get("password")

        if isinstance(username, str) and isinstance(password, str):
            user = User.query.filter_by(username=username.strip()).first()
            if user and len(password.encode("utf-8")) <= 72 and user.check_password(password):
                session["user_id"] = user.id
                return user_schema.dump(user), 200

        return {"errors": ["Invalid username or password."]}, 401


class CheckSession(Resource):
    def get(self):
        user_id = session.get("user_id")
        user = db.session.get(User, user_id) if user_id else None
        if not user:
            return {"errors": ["Unauthorized"]}, 401
        return user_schema.dump(user), 200


class Logout(Resource):
    def delete(self):
        if not session.pop("user_id", None):
            return {"errors": ["Unauthorized"]}, 401
        return "", 204
