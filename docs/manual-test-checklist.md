# Manual Test Checklist – Login & MFA

| Step | Expected result | Actual result | Pass/Fail | Date |
|---|---|---|---|---|
| 1. Open `/register`, enter name, email, and matching 8+ char password, submit | Account created with hashed password; redirected to `/login` | Not tested — Chrome remote debugging (`DevToolsActivePort`) is not enabled for browser automation | Not tested | 2026-12-30 |
| 2. On `/login`, enter wrong password and click Continue to MFA | Error `Invalid email or password.` shown (HTTP 401); password stays in field; no MFA screen | Not tested — Chrome remote debugging (`DevToolsActivePort`) is not enabled for browser automation | Not tested | 2026-12-30 |
| 3. Fail login 5 times in a row, then try a 6th time | 6th attempt blocked with HTTP 429 (`Too many failed attempts`) | Not tested — Chrome remote debugging (`DevToolsActivePort`) is not enabled for browser automation | Not tested | 2026-12-30 |
| 4. Log in with valid credentials (first time, no MFA secret) | Redirected to `/mfa/setup` showing QR code and manual key | Not tested — Chrome remote debugging (`DevToolsActivePort`) is not enabled for browser automation | Not tested | 2026-12-30 |
| 5. Scan QR code in authenticator app and enter wrong 6-digit code | Access denied (`Invalid 6-digit authenticator code.`) | Not tested — Chrome remote debugging (`DevToolsActivePort`) is not enabled for browser automation | Not tested | 2026-12-30 |
| 6. Enter valid 6-digit code from authenticator app | MFA enabled, `mfa_secret` encrypted in DB, user logged in | Not tested — Chrome remote debugging (`DevToolsActivePort`) is not enabled for browser automation | Not tested | 2026-12-30 |
| 7. Log out, log in again with valid password, enter valid 6-digit code on `/mfa/verify` | User authenticated and redirected to dashboard/home | Not tested — Chrome remote debugging (`DevToolsActivePort`) is not enabled for browser automation | Not tested | 2026-12-30 |
| 8. Try opening `/expenses/` or `/expenses/dashboard` while logged out | Redirected to `/login` (or `401` on `/api/expenses`) | Not tested — Chrome remote debugging (`DevToolsActivePort`) is not enabled for browser automation | Not tested | 2026-12-30 |
