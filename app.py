"""Entry point: registers the API routes."""
from config import api, app
from resources.auth import CheckSession, Login, Logout, Signup
from resources.expenses import ExpenseDetail, ExpenseList

api.add_resource(Signup, "/signup")
api.add_resource(Login, "/login")
api.add_resource(CheckSession, "/check_session")
api.add_resource(Logout, "/logout")
api.add_resource(ExpenseList, "/expenses")
api.add_resource(ExpenseDetail, "/expenses/<int(max=999999999):expense_id>")

if __name__ == "__main__":
    app.run(port=5555, debug=True)
