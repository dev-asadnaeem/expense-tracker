# Expense Tracker – System Architecture

## 1. Overview

This document outlines the system architecture for the Expense Tracker web application. The system follows a classic three-tier web architecture separating the presentation layer (Frontend), application logic layer (Backend), and data persistence layer (Database).

### Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend (`client/`)** | React 18, Vite 6, React Router 7, Tailwind CSS 3, Lucide Icons, Fetch API |
| **Backend (`server/`)** | Python 3, Flask 3.1.3, Werkzeug, Flask-WTF, `pyotp`, `qrcode`, `cryptography`, `gunicorn` |
| **Database** | MySQL 8.4 (`expense_tracker`) |
| **Version Control & CI/CD** | Git, GitHub, GitHub Actions (Azure Web App deployment) |

## 2. System Architecture Diagram

```mermaid
flowchart LR
    User(["User (Browser)"])

    subgraph Frontend["Frontend (client/ - React + Vite + Tailwind)"]
        UI["React Components & Pages"]
        JS["Fetch API (credentials: include)"]
    end

    subgraph Backend["Backend (server/ - Python / Flask)"]
        Routes["Flask JSON API (/api/*)"]
        Auth["Auth & TOTP MFA (pyotp / Fernet)"]
        Session["Signed Cookie Session"]
        DataAccess["Parameterized SQL Layer"]
    end

    subgraph Database["Database (MySQL)"]
        UsersTbl[("users")]
        ExpensesTbl[("expenses")]
    end

    User <-->|"Interacts with UI"| UI
    UI <--> JS
    JS <-->|"HTTP / HTTPS (JSON & Forms)"| Routes
    Routes --> Auth
    Routes --> Session
    Routes --> DataAccess
    DataAccess <-->|"SQL Queries"| UsersTbl
    DataAccess <-->|"SQL Queries"| ExpensesTbl
```

## 3. Component Interactions

1. **User ↔ Frontend**: The user interacts with HTML/CSS pages in the browser. JavaScript handles client-side validation, dynamic DOM updates, and asynchronous requests.
2. **Frontend ↔ Flask Backend**: The frontend sends HTTP/HTTPS requests (form submissions or JSON payloads) to Flask endpoints and receives rendered templates or JSON responses.
3. **Flask Backend ↔ MySQL Database**: Flask processes business logic, enforces authentication/authorization, and executes parameterized SQL queries against the `users` and `expenses` tables in MySQL.

## 4. Core Application Flows

### 4.1 User Registration & Login Flow

1. **Registration**:
   - User submits name, email, and password from the registration form.
   - Flask validates the input, checks that the email is not already registered, hashes the password, and inserts the new user into `users`.
   - Optionally, an MFA secret (`mfa_secret`) is generated so the user can link their authenticator app.
2. **Login**:
   - User submits email and password.
   - Flask retrieves the user record by email and verifies the password against the stored hash.
   - If valid, the user proceeds to MFA verification (if enabled) before a full authenticated session is established.

### 4.2 Multi-Factor Authentication (MFA) Flow

1. During MFA setup, the backend generates a unique `mfa_secret` stored in `users.mfa_secret` and presents a QR code / setup key to the user.
2. The user scans/enters the secret into a 6-digit TOTP authenticator app (e.g., Google Authenticator, Authy).
3. On login, after password verification, the user enters the current 6-digit code from their authenticator app.
4. Flask validates the 6-digit code against `users.mfa_secret`. Only upon successful verification is the user granted an authenticated session.

### 4.3 Expense Management (CRUD)

- **Add Expense**: Authenticated user submits `title`, `amount`, `category`, and `expense_date`. Flask attaches the current `session['user_id']` and inserts the record into `expenses`.
- **View Expenses**: Flask queries `expenses` filtered by `user_id = session['user_id']` and returns the user's records along with total expense calculations for the dashboard.
- **Update Expense**: User submits updated fields for a specific expense `id`. Flask verifies ownership (`WHERE id = ? AND user_id = ?`) before updating.
- **Delete Expense**: User requests deletion of an expense `id`. Flask verifies ownership (`WHERE id = ? AND user_id = ?`) before deleting.

## 5. User-Specific Data Isolation

- **Session-Based Identity**: Flask's default session is stored in a cryptographically signed client-side cookie. It stores only the authenticated user's `id` (never sensitive credentials such as passwords or MFA secrets).
- **Query-Level Scoping**: All database queries on `expenses` include `user_id = current_user_id`.
- **Ownership Verification**: Update and delete operations never trust client-supplied `user_id` values; they always enforce `session['user_id']` on the backend.

## 6. Security Considerations

- **Password Hashing**: Passwords are never stored in plaintext; they are hashed using a strong cryptographic hashing algorithm before storage in `users.password`.
- **Secure Sessions**: Flask's default session uses a cryptographically signed client-side cookie. The Flask secret key must be stored in environment variables (never hardcoded), and session cookies should be configured with `HttpOnly`, `Secure` (in production over HTTPS), and `SameSite` attributes.
- **CSRF Protection**: State-changing requests (such as registration, login, adding, updating, and deleting expenses) must be protected against Cross-Site Request Forgery (CSRF).
- **MFA Secret Protection**: MFA TOTP secrets stored in `users.mfa_secret` must be encrypted at rest and securely protected.
- **Authorization**: Protected routes require an active, MFA-verified session; unauthorized requests are rejected or redirected to login.
- **SQL Injection Prevention**: All MySQL queries use parameterized statements rather than string concatenation.
- **Credential Hygiene**: Database credentials, Flask secret keys, and environment configurations are excluded from Git/GitHub via `.gitignore`.
