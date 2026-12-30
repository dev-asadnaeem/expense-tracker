# Manual Testing Checklist – Login & MFA

| # | Test Case | Steps | Expected Result | Status |
|---|---|---|---|---|
| 1 | User Registration | Open `/register`, enter name, email, and 8+ char password, submit | Account created with hashed password; redirected to `/login` | [x] Passed |
| 2 | Invalid Login | Open `/login`, enter wrong password, submit | Shows `Invalid email or password.` (HTTP 401) | [ ] Pending |
| 3 | Login Attempt Limit | Fail login 5 times in a row | 6th attempt blocked with HTTP 429 | [ ] Pending |
| 4 | Mandatory MFA Setup | Log in with a new account (no `mfa_secret`), scan QR code, enter 6-digit code | `mfa_secret` encrypted & saved; user logged in | [ ] Pending |
| 5 | MFA Verification | Log out, log in again, enter 6-digit code on `/mfa/verify` | User authenticated and redirected to `/` | [ ] Pending |
| 6 | Expense Data Isolation | Log in as User A, try accessing User B's expense ID | Returns `404 Not Found` | [ ] Pending |
