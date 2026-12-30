# Expense Tracker

## 1. Project Overview

Expense Tracker is a web-based application that helps users manage and track their daily expenses.

Users can create an account, securely log in using Multi-Factor Authentication (MFA), and manage their personal financial records.

## 2. Problem Statement

Managing daily expenses manually can be difficult. Users may forget their spending details and struggle to track where their money goes.

This application provides a simple and secure platform to record, manage, and monitor expenses.

## 3. Project Objectives

- Allow users to register and log in securely.
- Implement Multi-Factor Authentication (MFA).
- Allow users to add new expenses.
- Allow users to view their expense records.
- Allow users to update and delete expenses.
- Display total expenses on a dashboard.
- Ensure users can only access their own financial records.

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| React 18 + Vite 6 | Frontend SPA & build tool |
| React Router 7 | Client-side routing |
| Tailwind CSS 3 + Lucide Icons | Responsive UI styling & icons |
| Python 3 + Flask 3.1.3 | Backend REST/JSON API & session auth |
| MySQL 8.4 | Relational database |
| `pyotp` + `qrcode` + `cryptography` | 6-digit TOTP MFA & encrypted secrets at rest |
| `Flask-WTF` + `Werkzeug` | CSRF protection & password hashing |
| `pytest` | Automated backend & security testing |
| Git & GitHub + GitHub Actions | Version control & CI/CD to Azure |

## 5. Main Features

1. User Registration
2. User Login
3. Multi-Factor Authentication
4. Expense Dashboard
5. Add Expense
6. View Expenses
7. Update Expense
8. Delete Expense
9. User Logout

## 6. Project Structure

```text
expense-tracker/
├── .github/workflows/       # GitHub Actions Azure CI/CD
├── client/                  # React + Vite + Tailwind CSS frontend
│   └── src/
│       ├── components/      # Layout, Toast, ExpenseFormModal
│       └── pages/           # Login, Register, Dashboard, Expenses
├── server/                  # Python + Flask + MySQL backend
│   ├── app/                 # Blueprints, JSON API (/api/*), models, MFA
│   └── tests/               # pytest test suite
├── docs/                    # Database design, ERD, System Architecture
├── README.md
└── .gitignore
```

## 7. Security

- Passwords will be securely hashed.
- MFA will be implemented using an authenticator application.
- User data will be protected through authentication and authorization.
- Sensitive credentials will not be committed to GitHub.

## 8. Project Status

Implementation complete across feature branches; ready for PR review and Azure deployment.

## How to Run Locally

```powershell
# 1. Activate virtual environment
.\venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy .env.example to .env and fill in your SECRET_KEY, MFA_ENCRYPTION_KEY, and MySQL credentials

# 4. Apply schema.sql to MySQL, then run the app
python run.py

# 5. Run automated tests
pytest -v
```

## AI Tools Used

- **Antigravity**: Used for planning, ERD & system architecture documentation, Flask/MySQL feature scaffolding, security hardening, and `pytest` test creation.

## Design Documentation

The following documents describe the system design and database structure, covering the database schema, entity relationships, application architecture, security, and data flow:

1. [Database Design](docs/database-design.md)
2. [Entity Relationship Diagram (ERD)](docs/erd.md)
3. [System Architecture](docs/system-architecture.md)
