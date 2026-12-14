# Expense Tracker API

A secure Flask REST API where each user records and manages their own expenses. It uses session-based authentication, bcrypt password hashing and paginated results, and works with the provided sessions client.

## Installation

```bash
pipenv install --dev
pipenv shell
flask db upgrade
python seed.py
```

`seed.py` resets the data and creates the users `demo`, `alice` and `brian` (password `password123`).

## Run

```bash
flask run --port 5555
```

Optionally set `SECRET_KEY` (required for any real deployment) and `DATABASE_URI`.

To use the frontend, run `npm install && npm start` inside `client-with-sessions`. It opens on port 4000 and proxies to port 5555.

## Endpoints

| Method | Path | Description | Success | Errors |
|---|---|---|---|---|
| POST | `/signup` | Create an account (`username`, `password`, `password_confirmation`) and log in | 201 | 422 |
| POST | `/login` | Log in (`username`, `password`) | 200 | 401 |
| GET | `/check_session` | Return the logged-in user | 200 | 401 |
| DELETE | `/logout` | Log out | 204 | 401 |
| GET | `/expenses?page=1&per_page=10` | List your expenses, newest first (`per_page` max 100) | 200 | 401 |
| POST | `/expenses` | Create an expense | 201 | 401, 422 |
| GET | `/expenses/<id>` | View one of your expenses | 200 | 401, 403, 404 |
| PATCH | `/expenses/<id>` | Update any fields of your expense | 200 | 401, 403, 404, 422 |
| DELETE | `/expenses/<id>` | Delete your expense | 204 | 401, 403, 404 |

Expense fields: `title`, `amount` (above 0), `category` (`food`, `transport`, `rent`, `utilities`, `school`, `other`) and optional `spent_on` (`YYYY-MM-DD`, default today).

## Tests

```bash
pytest
```
