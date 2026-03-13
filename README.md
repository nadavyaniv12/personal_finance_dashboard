# Personal Finance Dashboard

Full-stack personal finance manager — track accounts, log transactions, set budgets, and analyze spending by category.

![Django](https://img.shields.io/badge/Django-5.2-green) ![DRF](https://img.shields.io/badge/DRF-3.16-red) ![React](https://img.shields.io/badge/React-18-blue) ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue) ![JWT](https://img.shields.io/badge/Auth-JWT-orange)

---

## Features

- **JWT authentication** — secure login/register with access + refresh tokens
- **Multi-account tracking** — checking, savings, or any named account with live balances
- **Transaction log** — record deposits and withdrawals, filter by type, and view running totals
- **Budget management** — create date-bounded budgets per account with live progress bars and over-budget alerts
- **Category-based analysis** — tag transactions to categories and calculate spending by category
- **User data isolation** — all API views are scoped to the authenticated user; no cross-user data leakage

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend API | Django 5.2 + Django REST Framework |
| Auth | SimpleJWT (access + refresh tokens) |
| Database | PostgreSQL 16 |
| Frontend | React 18 + Vite |
| Styling | Tailwind CSS |
| HTTP client | Axios |

---

## Project Structure

```
personal_finance_dashboard/
├── backend/          # Django settings & root URLs
├── account/          # Account model, serializer, views, tests
├── budget/           # Budget model, serializer, views, tests
├── category/         # Category model, serializer, views, tests
├── transaction/      # Transaction model, serializer, views, tests
├── user/             # Registration, user-detail, auth tests
├── frontend/         # React/Vite app
│   └── src/
│       ├── pages/    # Dashboard, Accounts, Transactions, Budgets, Categories, Login, Register
│       └── context/  # AuthContext (JWT storage + refresh logic)
├── manage.py
└── requirements.txt
```

---

## Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL 16
- Node 20+

### Backend setup

```bash
# Clone and enter the project
git clone https://github.com/CoolK0912/personal_finance_dashboard.git
cd personal_finance_dashboard

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt

# Set environment variables (copy the example and fill in your values)
cp .env.example .env

# Create the PostgreSQL database
createdb finance_db

# Run migrations and start the server
python manage.py migrate
python manage.py runserver
```

### Frontend setup

```bash
cd frontend
npm install
npm run dev
```

The app will be available at `http://localhost:5173`.

---

## API Endpoints

| Method | Endpoint | Description | Auth |
|---|---|---|---|
| POST | `/api/register/` | Create a new user account | Public |
| POST | `/api/token/` | Obtain JWT access + refresh tokens | Public |
| POST | `/api/token/refresh/` | Refresh an expired access token | Public |
| GET | `/api/user/` | Retrieve authenticated user details | Required |
| GET / POST | `/api/accounts/` | List or create accounts | Required |
| GET / PUT / DELETE | `/api/accounts/{id}/` | Retrieve, update, or delete an account | Required |
| GET / POST | `/api/transactions/` | List or create transactions | Required |
| GET / PUT / DELETE | `/api/transactions/{id}/` | Retrieve, update, or delete a transaction | Required |
| GET / POST | `/api/budgets/` | List or create budgets | Required |
| GET / PUT / DELETE | `/api/budgets/{id}/` | Retrieve, update, or delete a budget | Required |
| GET / POST | `/api/categories/` | List or create categories | Required |
| GET / PUT / DELETE | `/api/categories/{id}/` | Retrieve, update, or delete a category | Required |

---

## Running Tests

```bash
python manage.py test
```

Tests are distributed across each app's `tests.py` and cover model creation, serializer validation, API endpoints, business logic (budget percentages, transaction aggregation), and edge cases.
