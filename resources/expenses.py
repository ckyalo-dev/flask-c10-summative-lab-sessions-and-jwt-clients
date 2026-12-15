"""CRUD endpoints for the logged-in user's expenses."""
from functools import wraps

from flask import request, session
from flask_restful import Resource
from marshmallow import ValidationError

from config import db
from models import Expense, User
from schemas import ExpenseSchema, error_list

expense_schema = ExpenseSchema()


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        user_id = session.get("user_id")
        if not user_id or not db.session.get(User, user_id):
            return {"errors": ["Unauthorized"]}, 401
        return view(*args, **kwargs)

    return wrapper


def find_owned(expense_id):
    """Return (expense, None), or (None, error response) if missing or not owned."""
    expense = db.session.get(Expense, expense_id)
    if not expense:
        return None, ({"errors": ["Expense not found."]}, 404)
    if expense.user_id != session["user_id"]:
        return None, ({"errors": ["Forbidden"]}, 403)
    return expense, None


class ExpenseList(Resource):
    method_decorators = [login_required]

    def get(self):
        page = db.paginate(
            db.select(Expense)
            .filter_by(user_id=session["user_id"])
            .order_by(Expense.spent_on.desc(), Expense.id.desc()),
            page=min(request.args.get("page", 1, type=int), 1000000),
            per_page=request.args.get("per_page", 10, type=int),
            max_per_page=100,
            error_out=False,
        )
        return {
            "expenses": expense_schema.dump(page.items, many=True),
            "page": page.page,
            "per_page": page.per_page,
            "total": page.total,
            "total_pages": page.pages,
        }, 200

    def post(self):
        try:
            data = expense_schema.load(request.get_json(silent=True) or {})
        except ValidationError as err:
            return {"errors": error_list(err)}, 422

        # The owner comes from the session, never from the request body.
        expense = Expense(**data, user_id=session["user_id"])
        db.session.add(expense)
        db.session.commit()
        return expense_schema.dump(expense), 201


class ExpenseDetail(Resource):
    method_decorators = [login_required]

    def get(self, expense_id):
        expense, error = find_owned(expense_id)
        return error or (expense_schema.dump(expense), 200)

    def patch(self, expense_id):
        expense, error = find_owned(expense_id)
        if error:
            return error
        try:
            data = expense_schema.load(request.get_json(silent=True) or {}, partial=True)
        except ValidationError as err:
            return {"errors": error_list(err)}, 422

        for key, value in data.items():
            setattr(expense, key, value)
        db.session.commit()
        return expense_schema.dump(expense), 200

    def delete(self, expense_id):
        expense, error = find_owned(expense_id)
        if error:
            return error
        db.session.delete(expense)
        db.session.commit()
        return "", 204
