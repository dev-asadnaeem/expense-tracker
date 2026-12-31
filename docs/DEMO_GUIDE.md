# Demo Guide

Read the first section until you can say it in your own words. Reviewers score how well you explain the work.

## 1. How the app works

**Architecture.** The browser loads a React app. React calls Flask at `/api/...`. Flask checks who you are, then reads or writes the database. In production, one Azure App Service runs Flask with Gunicorn, and Flask also sends out the built React files. That means one URL and no cross-site setup.

**Why Gunicorn?** Flask's own server is for development. Gunicorn is a production server that starts our app from `run.py`; `run:app` means "the `app` object in `run.py`".

**Sign-up and login.** The password is stored only as a hash, which cannot be turned back into the password. At login, Flask hashes what you typed and compares.

**MFA.** At first login the app creates a random secret and shows it as a QR code. The phone and the server now share that secret. Both combine it with the current time to get the same 6-digit code, which changes every 30 seconds. The phone needs no internet. The secret is encrypted in the database with `MFA_ENCRYPTION_KEY`.

**Two steps, two session states.** After the password, the session holds only `pending_mfa_user_id`, which opens nothing. After a correct code it holds `user_id`, and only then does the API answer.

**Data isolation.** Every expense query includes `WHERE user_id = ...`, taken from the session and never from the browser. Another user's expense returns 404.

**Database.** `users` and `expenses` are linked by a foreign key: one user has many expenses. Production uses Azure Database for MySQL, the same MySQL 8.4 as on my computer, so the same SQL works in both places.

**TLS.** The app and the database are two separate Azure services that talk over public addresses. TLS encrypts that traffic. The app also checks that the certificate is signed by a trusted authority and belongs to the right host name, so it cannot be tricked into talking to a fake server. The CA certificate in `server/certs` is public, so it is safe in GitHub.

**Pipeline.** A pull request runs tests and builds. A merge to `main` runs the same checks, then deploys, then opens the live app to confirm that Flask, React and the database all work. If any step fails, the run is red.

## 2. Ten-minute script

Before you start: open the live site once so it is awake, have your phone ready, and open the repository, one pull request and one Actions run in tabs.

| Time | Do | Say |
|---|---|---|
| 0:00 | Show the live URL | What the app is, and the three parts: React, Flask, MySQL |
| 1:00 | Register a new user | Passwords are hashed, minimum 8 characters |
| 2:00 | Log in with a wrong password, then the right one | The error does not say which field was wrong |
| 2:45 | Scan the QR code, enter a wrong code, then the right one | How phone and server make the same code |
| 4:00 | Add, edit and delete an expense, then show the dashboard | Totals come from SQL for this user only |
| 5:15 | Log in as a second user in a private window | The list is empty: data isolation |
| 6:00 | Open one pull request | The issue it closes, the diff, the passing check |
| 7:30 | Open one Actions run on `main` | Test, build, deploy, live check |
| 8:45 | Show a real problem you fixed | For example, a green run that never checked the live app |
| 9:30 | Finish | What you would improve next |

## 3. Likely questions

**What happens if a test fails?** The deploy job needs the test job, so nothing is deployed and the old version stays live.

**Does a green deploy mean the app works?** Not by itself. An upload can succeed while the app crashes, so the pipeline also checks three live URLs.

**Where are your secrets?** In Azure App Settings and GitHub Secrets. The repository has only `.env.example`, with placeholders.

**Why commit a certificate?** It is a public CA certificate, not a private key. It proves who the server is and gives no access.

**How do you prevent SQL injection?** Values are passed as parameters, never joined into the SQL text.

**What if someone steals a password?** They still need the 6-digit code from the phone.

**Why did you move from TiDB to Azure MySQL?** TiDB refused the username and password saved in Azure. Azure MySQL could now be created in the same region as the app, within the free trial credit, so the app and database are in one place. The queries did not change.

**Who can reach the database?** Its firewall allows only the outbound addresses of the app and my own computer. A password and verified TLS are still needed after that.

**What is a publish profile, and is there something better?** It is a deployment credential stored in GitHub Secrets. OIDC is better because it uses short-lived tokens with no stored password. It needs an identity set up in Azure first.

**What are the known limits?** Wrong passwords are limited to 5 in 5 minutes, and wrong MFA codes the same way. The counter is kept in memory, so a restart clears it.

**Did AI write this?** Say honestly which tools you used and for what (see the README), then explain any file they pick. Practise with `db.py`, `auth.py` and `deploy-azure.yml`.
