# Expense Tracker – Progress Tracker

## Phase A: Feature Branches (Build, Test, Commit, Push)
- [x] `1. feature/flask-setup` — Flask app factory, homepage, MySQL connection, production `SECRET_KEY` check, DB error logging (pushed to `origin/feature/flask-setup`)
- [x] `2. feature/user-registration` — schema, registration, password hashing
- [x] `3. feature/authentication-mfa` — login, logout, mandatory TOTP MFA (`pyotp`, `qrcode`), encrypted secrets
- [x] `4. feature/expense-crud` — add, view, edit, delete own expenses
- [ ] `5. feature/dashboard` — categories, history, summaries
- [ ] `6. feature/testing-security` — error pages, attempt limits, tests, manual login/MFA checklist and results
- [ ] `7. feature/deployment` — `README.md` (including AI tools used), GitHub Actions deploy to Azure on merge to `main`

## Phase B: PRs, Intern Review & Merge (Starts when "intern added")
- [ ] PR 1: `feature/flask-setup` -> `main`
- [ ] PR 2: `feature/user-registration` -> `main`
- [ ] PR 3: `feature/authentication-mfa` -> `main`
- [ ] PR 4: `feature/expense-crud` -> `main`
- [ ] PR 5: `feature/dashboard` -> `main`
- [ ] PR 6: `feature/testing-security` -> `main`
- [ ] PR 7: `feature/deployment` -> `main`
- [ ] Post-launch: Log 2 bugs/improvements as Issues and fix 1
