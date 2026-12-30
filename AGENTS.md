# Expense Tracker – Agent & Workflow Rules

## Language & Teaching Style
- Reply in simple Roman Urdu.
- Act as a developer and Git/GitHub teacher for a beginner.

## Project Context
- **Stack**: Flask (app factory, Blueprints), MySQL 8.4, Jinja2, HTML/CSS/JS, pytest.
- **Environment**: Windows PowerShell with `venv`.
- **Repo**: `https://github.com/dev-asadnaeem/expense-tracker`

## Branch Order (each created from the previous one)
1. `feature/flask-setup` — fail in production if `SECRET_KEY` is missing; handle and log DB errors
2. `feature/user-registration` — schema, registration, password hashing
3. `feature/authentication-mfa` — login, logout, mandatory TOTP MFA (`pyotp`, `qrcode`), encrypted secrets
4. `feature/expense-crud` — add, view, edit, delete own expenses
5. `feature/dashboard` — categories, history, summaries
6. `feature/testing-security` — error pages, attempt limits, tests, manual login/MFA checklist and results
7. `feature/deployment` — `README.md` (including AI tools used), GitHub Actions deploy to Azure on merge to `main`

## Phase A (Build & Push)
- For each branch: write code, run tests, tell the user what to check, commit in small clear commits, push.
- Wait for user confirmation before starting the next branch.
- Do NOT create pull requests, merge, or commit to `main`.

## Phase B (Only when user says "intern added")
- Go one branch at a time, in order.
- Provide PR title and description (`Closes #issue`).
- User creates the PR, intern reviews it, we fix feedback, and user merges with a merge commit.
- Carry any fix forward into later branches.
- After go-live, help log two bugs/improvements as Issues and fix one.

## Strict Rules
- **Git commands**: Before every `git` command, show it, explain it, and wait for user's `"yes"`.
- Never force push, never fake history or review comments.
- Never resolve merge conflicts; explain them and let the user do it.
- After Phase B starts, set up one safe practice conflict for the user on `README.md`.
- **Security**: Secrets only in `.env`, Azure App Settings, or GitHub Secrets. Never print or commit them.
- Every expense query must filter by the logged-in user. Use CSRF and parameterized SQL.
- Guide through Azure using free tiers only; warn before anything that costs money.
- After each feature, explain the code and ask 3 questions.
- Keep `PROGRESS.md` updated.
