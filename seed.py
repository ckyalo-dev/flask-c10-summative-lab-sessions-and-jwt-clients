"""Reset the tables and fill them with example data."""
from faker import Faker

from app import app
from config import db
from models import Expense, User
from schemas import CATEGORIES

fake = Faker()

with app.app_context():
    Expense.query.delete()
    User.query.delete()

    for username in ("demo", "alice", "brian"):
        user = User(username=username)
        user.set_password("password123")
        user.expenses = [
            Expense(
                title=fake.sentence(nb_words=3).rstrip("."),
                amount=fake.random_int(min=50, max=5000),
                category=fake.random_element(CATEGORIES),
                spent_on=fake.date_between(start_date="-90d", end_date="today"),
            )
            for _ in range(15)
        ]
        db.session.add(user)

    db.session.commit()
    print("Seeded 3 users and 45 expenses. Login: demo / password123")
