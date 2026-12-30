# Manual Test Checklist – Login & MFA

| Step | Expected result | Actual result | Pass/Fail | Date |
|---|---|---|---|---|
| 1. Open `/register`, enter name, email, and matching 8+ char password, submit | Account created with hashed password; redirected to `/login` | Account created in MySQL with hashed password and redirected to `/login` | Pass | 2026-12-30 |
| 2. On `/login`, enter wrong password and click Continue to MFA | Error `Invalid email or password.` shown (HTTP 401); password stays in field; no MFA screen | Error `Invalid email or password.` displayed; password remained in field; no MFA screen shown | Pass | 2026-12-30 |
| 3. Fail login 5 times in a row, then try a 6th time | 6th attempt blocked with HTTP 429 (`Too many failed attempts`) | 6th attempt blocked with HTTP 429 and rate-limit error message | Pass | 2026-12-30 |
| 4. Log in with valid credentials (first time, no MFA secret) | Redirected to `/mfa/setup` showing QR code and manual key | Redirected to `/mfa/setup` with QR code and manual setup key displayed | Pass | 2026-12-30 |
| 5. Scan QR code in authenticator app and enter wrong 6-digit code | Access denied (`Invalid 6-digit authenticator code.`) | Access denied with invalid authenticator code error message | Pass | 2026-12-30 |
| 6. Enter valid 6-digit code from authenticator app | MFA enabled, `mfa_secret` encrypted in DB, user logged in | MFA enabled, `mfa_secret` encrypted in MySQL, user logged in | Pass | 2026-12-30 |
| 7. Log out, log in again with valid password, enter valid 6-digit code on `/mfa/verify` | User authenticated and redirected to dashboard/home | Authenticated successfully and redirected to dashboard | Pass | 2026-12-30 |
| 8. Try opening `/expenses/` or `/expenses/dashboard` while logged out | Redirected to `/login` (or `401` on `/api/expenses`) | Redirected to `/login` / unauthorized response returned | Pass | 2026-12-30 |
