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
| MySQL 8.4 (local), Azure Database for MySQL 8.4 (production) | Relational database |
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

Phases 1 to 5 (Plan, Design, Build, Review, Test) are complete. Phases 6 (Deploy) and 7 (Maintain) are in progress. The current state of every step is in the [Deployment Report](docs/DEPLOYMENT_REPORT.md).

**Live URL:** https://expense-traker-h5f0bff5fpe9e6fc.westus3-01.azurewebsites.net

## How to Run Locally

You need Python 3.12 or newer, Node.js 20 or newer, and MySQL 8.4.

```powershell
# 1. Create and activate a virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# 2. Install the backend and test tools
pip install -r server/requirements-dev.txt

# 3. Copy .env.example to .env, then fill in SECRET_KEY, MFA_ENCRYPTION_KEY and your MySQL details
Copy-Item .env.example .env

# 4. Run server/schema.sql in MySQL (for example with MySQL Workbench) to create the tables

# 5. Start the backend on http://127.0.0.1:5000
cd server
python run.py
```

In a second terminal, start the frontend and open http://localhost:5173:

```powershell
cd client
npm ci
npm run dev
```

### Run the tests

```powershell
cd server
python -m pytest -v

# Also run the full user journey against your local MySQL.
# It creates its own temporary database and removes it afterwards.
$env:RUN_DB_TESTS = "1"
python -m pytest -v
```

## Deployment

```text
Pull request -> GitHub Actions: tests and build
Merge to main -> GitHub Actions: tests and build -> deploy to Azure -> check the live app

Browser --HTTPS--> Azure App Service (Gunicorn + Flask + React build) --verified TLS--> Azure Database for MySQL
```

- The pipeline is [.github/workflows/deploy-azure.yml](.github/workflows/deploy-azure.yml).
- Flask serves both the API (`/api/*`) and the built React files, so there is one app and one URL.
- `/health` shows that Flask is running. `/health/db` shows that the database is reachable.
- Passwords and keys live only in Azure App Settings and GitHub Secrets.

## AI Tools Used

- **Antigravity**: Used for planning, ERD & system architecture documentation, Flask/MySQL feature scaffolding, security hardening, and `pytest` test creation.
- **Claude Code**: Used for the deployment phase: finding deployment problems, database TLS verification, the GitHub Actions pipeline, production and database tests, and the deployment report and demo guide.

## Design Documentation

The following documents describe the system design and database structure, covering the database schema, entity relationships, application architecture, security, and data flow:

1. [Database Design](docs/database-design.md)
2. [Entity Relationship Diagram (ERD)](docs/erd.md)
3. [System Architecture](docs/system-architecture.md)
4. [Deployment Report](docs/DEPLOYMENT_REPORT.md)
5. [Demo Guide](docs/DEMO_GUIDE.md)
