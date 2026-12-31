# Expense Tracker – Progress Tracker

## Phase A: Feature Branches (Build, Test, Commit, Push)
- [x] `1. feature/flask-setup` — Flask app factory, homepage, MySQL connection, production `SECRET_KEY` check, DB error logging (pushed to `origin/feature/flask-setup`)
- [x] `2. feature/user-registration` — schema, registration, password hashing
- [x] `3. feature/authentication-mfa` — login, logout, mandatory TOTP MFA (`pyotp`, `qrcode`), encrypted secrets
- [x] `4. feature/expense-crud` — add, view, edit, delete own expenses
- [x] `5. feature/dashboard` — categories, history, summaries
- [x] `6. feature/testing-security` — error pages, attempt limits, tests, manual login/MFA checklist and results
- [x] `7. feature/deployment` — `README.md` (including AI tools used), GitHub Actions deploy to Azure on merge to `main`
- [x] `8. feature/react-frontend-api` — Separate `client/` (React + Vite + Tailwind + Lucide) & `server/` (Flask JSON API, pagination, search, monthly chart)

## Phase B: PRs, Intern Review & Merge (Starts when "intern added")
- [x] PR 1: `feature/flask-setup` -> `main`
- [x] PR 2: `feature/user-registration` -> `main`
- [x] PR 3: `feature/authentication-mfa` -> `main`
- [x] PR 4: `feature/expense-crud` -> `main`
- [x] PR 5: `feature/dashboard` -> `main`
- [x] PR 6: `feature/testing-security` -> `main`
- [x] PR 7: `feature/deployment` -> `main`
- [x] PR 23: Azure deployment pipeline and fixes -> `main`
- [x] PR 24: input limits and MFA code limit -> `main` (first fully green deployment)
- [x] Production database moved to Azure Database for MySQL; live app tested with a real account
- [x] Post-launch: fix 1 finding (very large amount caused error 500)
- [x] Post-launch: log the 2 findings as GitHub Issues (#25 fixed, #26 open)
