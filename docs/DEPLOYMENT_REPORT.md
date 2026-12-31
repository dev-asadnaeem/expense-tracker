# Deployment Report

Phases 6 (Deploy) and 7 (Maintain). Started 2026-12-31 on branch `fix/azure-production-deployment`.

Status words: **PASS** tested and worked, **FAIL** error remains, **PENDING** needs a manual step or approval, **NOT TESTED** not checked yet.

## 1. Current position

**The live app is running and connected to its database.** The owner signed up, logged in, set up MFA with a phone and saved an expense on the live app. The fixes for E14 and E15 went live with PR 24. Run 11 is the first fully green deployment.

Live address: https://expense-traker-h5f0bff5fpe9e6fc.westus3-01.azurewebsites.net

The production database is now Azure Database for MySQL. TiDB Cloud is no longer used by the app; nothing was deleted there.

## 2. Problems found

| # | Problem | Status |
|---|---|---|
| E1 | Workflow runs 1 and 2 failed at "Install dependencies" | PASS, fixed earlier in PR 22 |
| E2 | Run 4 was green but never checked that the app works | PASS, runs 8 and 9 went red when the database check failed |
| E3 | Database connection did not verify the server certificate | PASS, the live app connects with verified TLS |
| E4 | `/login`, `/register`, `/expenses` opened the old pages instead of React | PASS locally |
| E5 | `FLASK_DEBUG=1` could turn on debug mode in production | PASS |
| E6 | The guessed Azure address does not exist | PASS, real address found |
| E7 | The live app crashes at startup because its Python packages are not installed | PASS, fixed by run 8 |
| E8 | Database error logs could include the user name and IP address | PASS |
| E9 | Test tools were installed in production, and README setup steps were wrong | PASS |
| E10 | `PROGRESS.md` had merge conflict markers committed in it | PASS |
| E11 | Runs 6 and 7 could not deploy: the app was stopped by the free plan's daily quota | PASS, run 8 deployed |
| E12 | TiDB refused the username and password saved in Azure | PASS, replaced by Azure MySQL |
| E13 | The app could not reach Azure MySQL | PASS |
| E14 | Values too large for the database caused error 500 | PASS, confirmed on the live app |
| E15 | Wrong MFA codes had no attempt limit | PASS locally, deployed, NOT TESTED live |
| E16 | Conflict markers left in an unused stylesheet | PASS |
| E17 | Azure MySQL refused the password saved in the app settings | PASS |

## 3. Error details

### E1

| Field | Detail |
|---|---|
| Error number and date | E1, 2026-12-30 |
| Where | GitHub Actions, runs 1 and 2 |
| Error message | Step "Install dependencies": `Process completed with exit code 1.` (full log needs sign-in) |
| Root cause | The workflow ran `pip install -r requirements.txt` in the root, but the file had moved to `server/`. Based on comparing the workflow and files at those commits |
| Solution | PR 22 changed the path to `server/requirements.txt` |
| Result | PASS: run 4 completed that step |
| Prevention | Pull requests now run the same checks before merging |

### E2

| Field | Detail |
|---|---|
| Error number and date | E2, 2026-12-31 |
| Where | GitHub Actions |
| Error message | None, which was the problem |
| Root cause | The deploy job ended after uploading the files |
| Solution | The package is started with Gunicorn before deploying, and `/health`, `/` and `/health/db` are checked on the live site afterwards |
| Result | PASS: runs 8 and 9 deployed, then went red because `/health/db` failed |
| Prevention | A broken live app now makes the run fail |

### E3

| Field | Detail |
|---|---|
| Error number and date | E3, 2026-12-31 |
| Where | `server/app/db.py` |
| Error message | None: the connection would have been encrypted without checking who the server was |
| Root cause | No TLS options were passed to the database connector |
| Solution | Any database that is not on the local computer now needs a trusted certificate and a matching host name. The public CA file is now `server/certs/database-ca.pem`, which covers Azure MySQL and TiDB |
| Result | PASS, the live app connects with verified TLS |
| Prevention | `test_remote_database_always_uses_verified_tls` |

### E4

| Field | Detail |
|---|---|
| Error number and date | E4, 2026-12-31 |
| Where | Local, using the production React build |
| Error message | No error: the older Jinja2 page was returned |
| Root cause | Older Flask pages use the same addresses as React pages, and Flask matched them first |
| Solution | `serve_react_pages` in `routes.py` answers those addresses with the React app when a build exists |
| Result | PASS: all six addresses return React |
| Prevention | `test_every_react_url_opens_the_react_app` |

### E5

| Field | Detail |
|---|---|
| Error number and date | E5, 2026-12-31 |
| Where | Local, found by a new test |
| Error message | `AssertionError: assert True is False` for `app.debug` |
| Root cause | Flask reads `FLASK_DEBUG` even when `FLASK_ENV=production` |
| Solution | Debug is forced off in production |
| Result | PASS |
| Prevention | `test_production_settings_are_secure` |

### E6

| Field | Detail |
|---|---|
| Error number and date | E6, 2026-12-31 |
| Where | Azure |
| Error message | `Non-existent domain` for `expense-traker.azurewebsites.net` |
| Root cause | Azure gave the app a longer address that includes extra characters and the region |
| Solution | Read "Default domain" on the Overview page: https://expense-traker-h5f0bff5fpe9e6fc.westus3-01.azurewebsites.net |
| Result | PASS |
| Prevention | The pipeline uses the address Azure returns, not a guess |

### E7

| Field | Detail |
|---|---|
| Error number and date | E7, 2026-12-31 |
| Where | Azure App Service, live app |
| Error message | `ModuleNotFoundError: No module named 'dotenv'`, then `ContainerStartupFailure`. Visitors see `503 Service Unavailable` |
| Root cause | Confirmed in the Azure log. The deployment copied the files, but `SCM_DO_BUILD_DURING_DEPLOYMENT` is not set, so Azure never installed `requirements.txt`. The log also says `Could not find virtual environment directory /home/site/wwwroot/antenv` |
| Solution | Add `SCM_DO_BUILD_DURING_DEPLOYMENT` = `true`, then deploy again. The setting only acts during a deployment, so a restart is not enough |
| Result | PASS: after run 8, `/`, `/login` and `/health` returned 200 |
| Prevention | The pipeline now fails if the live app does not answer |

The Startup Command was also empty and was set on 2026-12-31. This did not cause the crash, because Azure detected `run:app` by itself. It makes the start command and the 600 second timeout explicit.

### E8, E9, E10

| Field | E8 | E9 | E10 |
|---|---|---|---|
| Date and place | 2026-12-31, `db.py` | 2026-12-31, `requirements.txt`, README | 2026-12-31, `PROGRESS.md` |
| Error message | None | None | `<<<<<<< HEAD` in the file |
| Root cause | The full connector message was logged | One file served both tests and production; README had old paths | A conflict was committed unresolved |
| Solution | Log only the error type and number | Added `requirements-dev.txt`, corrected README | Removed the markers and kept both sides' content |
| Result | PASS | PASS | PASS |
| Prevention | A test checks the log text | CI installs from these files | Search for `<<<<<<<` before committing |

### E11

| Field | Detail |
|---|---|
| Error number and date | E11, 2026-12-31 |
| Where | GitHub Actions runs 6 and 7, step "Deploy to Azure Web App" |
| Error message | `Site Disabled (CODE: 403)`; Azure showed the app status "Quota exceeded" |
| Root cause | The free F1 plan has a daily CPU quota. When it is used up, Azure stops the app and refuses deployments |
| Solution | Waited until the app was available again, then run 8 deployed. No paid plan was bought |
| Result | PASS |
| Prevention | Do not refresh or test the live app more than needed. It can happen again on this plan |

### E12

| Field | Detail |
|---|---|
| Error number and date | E12, 2026-12-31 |
| Where | Live app, `/health/db` |
| Error message | `errno=1045` in the Azure log (access denied) |
| Root cause | TiDB refused the username and password pair saved in Azure. The values were not viewed, so which one was wrong is not known |
| Solution | The owner chose to move to Azure Database for MySQL instead |
| Result | PASS: TiDB is no longer used |
| Prevention | The pipeline checks the live database after every deployment |

### E13

| Field | Detail |
|---|---|
| Error number and date | E13, 2026-12-31 |
| Where | Live app, `/health/db` |
| Error message | `errno=2003` in the Azure log (cannot connect), after about 11 seconds |
| Root cause | The MySQL firewall did not yet allow the app. The app can use any of 43 outbound addresses, and Azure adds the rules one at a time, about one per minute |
| Solution | One single-address rule for each of the 43 addresses. "Allow access from any Azure service" stays off, because it would let other customers' Azure services reach the server |
| Result | PASS: `errno=2003` stopped before all rules were in place, and all 43 rules now exist |
| Prevention | If the App Service plan changes, its addresses can change too, so compare them with the firewall rules |

### E14

| Field | Detail |
|---|---|
| Error number and date | E14, 2026-12-31 |
| Where | `POST /api/expenses`, `POST /api/auth/register` and the older form pages. Found in code review and proved locally before go-live, then confirmed by the owner on the live app |
| Error message | `500 Internal Server Error`; the page shows `Request failed (500)` |
| Root cause | The server did not check the limits of the database columns. An amount of 100000000, `nan` or `inf`, a title over 150 characters, a name over 100 or an email over 150 reached MySQL and was refused there |
| Solution | `server/app/validation.py` checks these limits and answers 400 with a clear message |
| Result | PASS: the same amount gave 500 before PR 24 and 400 with a clear message after it |
| Prevention | `server/tests/test_input_limits.py` |

### E15

| Field | Detail |
|---|---|
| Error number and date | E15, 2026-12-31 |
| Where | MFA verification. Found in code review and proved locally, before go-live |
| Error message | None, which was the problem |
| Root cause | Only wrong passwords were counted. Someone who knew a password could keep guessing codes |
| Solution | 5 wrong codes in 5 minutes block that user's MFA step for up to 5 minutes. Logging in again does not reset the count |
| Result | PASS locally. Deployed with PR 24, but nobody has entered more than five wrong codes on the live app yet |
| Prevention | `test_wrong_mfa_codes_are_limited_even_after_logging_in_again` |

### E16

`app/static/css/style.css` still had three merge conflict marker lines. The current pages do not use this file. The lines were removed on 2026-12-31 and the tests passed before and after: PASS.

### E17

| Field | Detail |
|---|---|
| Error number and date | E17, 2026-12-31 |
| Where | Live app, `/health/db`, as soon as E13 was solved |
| Error message | `errno=1045` in the Azure log (access denied) |
| Root cause | `MYSQL_PASSWORD` in App Service was not the server's password. The same user name worked from the owner's computer. The value was not viewed, so whether it was old or mistyped is not known |
| Solution | The owner entered the password again in a prompt that shows only stars. It was not displayed or stored in any file |
| Result | PASS: after the restart, `/health/db` returned 200 |
| Prevention | Check `/health/db` after changing any database setting. 2003 means the server cannot be reached; 1045 means a wrong user name or password |

## 4. Files changed

| File | Change |
|---|---|
| `.github/workflows/deploy-azure.yml` | Pull request checks, real MySQL tests, clean package, Gunicorn start test, live check |
| `server/app/db.py` | Verified TLS, 10 second connection timeout, safer logging |
| `server/app/__init__.py` | Debug off and MFA key checked in production |
| `server/app/mfa.py` | Clear error for a missing or invalid MFA key |
| `server/app/routes.py` | React pages win on shared addresses; new `/health/db` |
| `server/certs/database-ca.pem` | Public CA certificates for Azure MySQL and TiDB |
| `server/app/validation.py` | Limits that match the database columns |
| `server/app/api.py`, `server/app/auth.py`, `server/app/expenses.py` | Use the limits; count wrong MFA codes |
| `server/tests/test_input_limits.py` | Tests for E14 and E15 |
| `server/requirements.txt`, `server/requirements-dev.txt` | Production and test packages separated |
| `server/tests/test_production.py`, `server/tests/test_integration_db.py` | New tests |
| `.env.example`, `README.md`, `PROGRESS.md`, `docs/DEMO_GUIDE.md` | Documentation |

## 5. Settings needed

**Azure App Service `Expense-Traker`** (two settings added on 2026-12-31, with the owner's approval)

| Where | Value needed | Found |
|---|---|---|
| Configuration, Startup Command | `gunicorn --bind=0.0.0.0 --timeout 600 run:app` | Was empty, now set, PASS |
| Environment variables | `SCM_DO_BUILD_DURING_DEPLOYMENT` = `true` | Was missing, now set, PASS |
| Configuration, Python version | 3.12, the version used in CI | 3.12, PASS |
| Configuration, HTTPS Only | On | HTTP redirects to HTTPS, PASS |
| Overview, pricing tier | Free or low cost | Free (F1), PASS |
| Subscription | Azure for Students | "Azure Plan" subscription, described by the owner as the 1 month $200 free trial. **Does not match the assignment**: ask the mentor. The credit ends on 27 January 2027 |

The resources are the App Service, its free plan and the MySQL server. Deleting nothing was needed.

**Azure MySQL server** (created on 2026-12-31 with the owner's approval)

| Item | Value |
|---|---|
| Size | Burstable B1ms, 20 GB, MySQL 8.4, same region as the app |
| Cost | Azure estimated $14.71 a month, before the free allowance shown in the form (750 hours and 32 GB). $200 credit was unused |
| Encryption | TLS is required |
| Extras that cost money | High availability, geo-redundant backup and storage autogrow are off |
| App settings | `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_DATABASE` changed; the owner entered `MYSQL_PASSWORD` |
| Data | New empty tables from `server/schema.sql`. The owner decided the old data was not needed |

After 27 January 2027 the account may need an upgrade to pay-as-you-go, and the server can then cost money.

**`MFA_ENCRYPTION_KEY`:** the new database started empty, so no existing user depends on an older key. Changing the key later would lock out every user.

**GitHub Secrets:** `AZURE_WEBAPP_NAME` and `AZURE_WEBAPP_PUBLISH_PROFILE`. The successful deploy step in run 4 used both.

**OIDC** is not set up. It would need an Azure identity, a federated credential for this repository's `production` environment, the Website Contributor role on the app, and three GitHub values: client ID, tenant ID and subscription ID. A student account may not be allowed to create the identity.

## 6. Database compatibility

Production and local development both use MySQL 8.4, so no query was changed. `server/schema.sql` only creates what is missing; it does not drop or change existing tables.

## 7. Test results

Run on Windows with Python 3.15, first with newer packages, then again with the exact production versions. CI will use Python 3.12 on Linux.

| Test | Status | Evidence |
|---|---|---|
| Existing tests before changes | PASS | 31 passed |
| All tests after the first changes, with local MySQL | PASS | 46 passed |
| All tests now, with local MySQL | PASS | 55 passed |
| Python dependencies, pinned versions | PASS | Installed in a temporary environment; 46 passed again |
| Flask startup | PASS | Production settings test |
| Gunicorn | PASS | Started in GitHub Actions on Linux |
| React build | PASS | `npm run build` |
| Database TLS | PASS | See below |
| Database connection with real credentials | PASS | Live `/health/db` returned 200 four times in a row |
| Registration, login, wrong password | PASS locally | Integration test |
| MFA setup, valid and invalid codes | PASS locally | Integration test with generated codes |
| Live pages and their JavaScript and CSS files | PASS | `/`, `/login`, `/register` and `/expenses` returned 200 |
| Live private data without login | PASS | `/api/auth/me`, `/api/expenses` and the summary returned 401 |
| Live sign-up with empty fields | PASS | Refused with 400 |
| Live login with an unknown account | PASS | Refused with 401, after a database lookup |
| Live MFA step without a password first | PASS | Refused with 401 |
| Live HTTP address | PASS | Redirects to HTTPS |
| Live sign-up with a real account | PASS | Done by the owner; the server returned 201 |
| Live login with the right password | PASS | Done by the owner; 200 |
| Live MFA setup with a phone | PASS | Done by the owner; the code was accepted with 200 |
| Live add expense, expense list and dashboard data | PASS | Done by the owner; 201 and 200, and the expense appears in the list |
| Live edit, delete and logout | PASS | Done by the owner; each returned 200 |
| Live wrong password on a real account | PASS | Refused with 401 |
| Live limit on wrong passwords | PASS | After 5 wrong passwords the next login returned 429 |
| Live second login, which asks only for a code | PASS | Done by the owner after the block ended; 200 |
| Live wrong MFA code | PASS | Three wrong codes were refused with 401, then the right one was accepted |
| Live limit on wrong MFA codes (E15) | NOT TESTED | Before the fix only three wrong codes were tried |
| Live expense with a very large amount (E14) | PASS | 500 before the fix, 400 with a clear message after it. Tested by the owner |
| Add, edit, delete expense | PASS locally | Integration test |
| Data isolation | PASS locally | Second user got 404 |
| Dashboard | PASS locally | Totals checked |
| Production frontend, public access | PASS | `/` and `/login` returned 200 |
| Live health endpoint | PASS | `/health` returned 200 |
| Health endpoint | PASS locally | Returned 200 |
| GitHub Actions CI | PASS | Tests, build and Gunicorn in runs 5, 8 and 9 |
| GitHub Actions CD | PASS | Run 11: tests, deployment and all three live checks. Runs 6 to 9 had failed (E11, E12, E13, E17) |

The database tests used a temporary local database, which was removed. TLS was first tested against the real TiDB address with a made-up user name, so no password was used. The same test against the Azure MySQL server also accepted the certificate and refused the made-up user:

| Connection | Result |
|---|---|
| With our TLS settings | Certificate accepted, then the made-up user was refused |
| Without TLS | Refused by TiDB |
| Host name that does not match | Refused by our app: `CERTIFICATE_VERIFY_FAILED` |
| Unrelated CA file | Still accepted, because the connector also trusts the system's public authorities and TiDB's certificate comes from one of them |

## 8. Phases and submission

| Item | Status |
|---|---|
| Phase 6: Deploy | PASS |
| Phase 7: Maintain, two issues and one fix after go-live | PENDING: two findings and one fix are done, but the GitHub issues are not logged yet |
| Repository link | PASS, the repository is public |
| Live Azure URL | PASS, the app and database respond |
| README | PASS, live URL added |
| Demo script | PASS, see `DEMO_GUIDE.md` |

### Weaknesses seen in code review, before go-live

E14 and E15 are fixed in code. One is left: the counter for wrong passwords and codes is in memory, so a restart clears it.

### Findings after go-live

| # | Type | Finding on the live app | Status |
|---|---|---|---|
| 1 | Bug | Saving a very large amount shows `Request failed (500)` (E14) | Fixed in PR 24 and confirmed live. Issue to be logged. PR 24 says "Closes #24", which is its own number, so it closed no issue |
| 2 | Improvement | When login is blocked, the page always says "try again in 5 minutes", not how much time is left. The owner had to retry four times | Open. Issue to be logged |

## 9. Summary

**Works live:** the full pipeline, all pages, the database connection with verified TLS, sign-up, login, MFA setup, adding, listing, editing and deleting expenses, logout, the limit on wrong passwords, and refusal of requests without login.

**Works locally, not tried live:** the limit on wrong MFA codes (E15).

**Steps left:**

1. The owner logs the two findings from section 8 as GitHub issues and closes the first one with a note that PR 24 fixed it.
2. Before 27 January 2027, decide what to do with the MySQL server so it does not cost money.
3. Ask the mentor whether the free trial is accepted in place of Azure for Students.

## 10. Action log

| Date | Action | Result |
|---|---|---|
| 2026-12-31 | Checked branches, status, commits and stash | `main` matched GitHub. One stash and one stray untracked file were left alone |
| 2026-12-31 | Searched the history for secret values and secret files | Only placeholders found |
| 2026-12-31 | Read all code, tests, documents, workflow runs, issues and pull requests | Problems in section 2 |
| 2026-12-31 | Opened Azure and TiDB in the browser | Sign-in pages, no settings viewed or changed |
| 2026-12-31 | Checked the CA file | ISRG Root X1, valid to 2035, no private key |
| 2026-12-31 | Changed the files in section 4 and ran the tests | Section 7 |
| 2026-12-31 | Pushed `fix/azure-production-deployment` to GitHub | Done. Pull request not opened yet |
| 2026-12-31 | Viewed Azure app, settings names, logs, resources and subscription | E7 confirmed. Nothing changed |
| 2026-12-31 | Requested `/`, `/health`, `/login` and `/api/auth/me` on the live app | All returned 503 |
| 2026-12-31 | Saved the Startup Command and `SCM_DO_BUILD_DURING_DEPLOYMENT` in Azure | Both saved. Existing settings not changed. Live app still down until the next deployment |
| 2026-12-31 | PR 23 merged by the owner; run 8 deployed | Live app started, database still refused (E12) |
| 2026-12-31 | Created the Azure MySQL server after checking cost and credit | Created |
| 2026-12-31 | Changed the CA file and merged `feature/azure-mysql` into `main` with approval | Run 9 deployed; its database check failed (E13) |
| 2026-12-31 | Added 43 firewall rules and changed four app settings; the owner entered the password and created the tables | `users` and `expenses` exist |
| 2026-12-31 | Read the app's error numbers in the Azure log | `errno=2003`, so the firewall was the cause (E13) |
| 2026-12-31 | Fixed E14 and E15 and pushed `fix/input-and-mfa-limits` | 55 tests passed. Not merged or deployed |
| 2026-12-31 | All 43 firewall rules finished | The error changed from 2003 to 1045 (E17) |
| 2026-12-31 | The owner entered the database password again | Live database connected |
| 2026-12-31 | Ran the live checks that need no password | All passed, section 7 |
| 2026-12-31 | The owner signed up, logged in, set up MFA and added an expense on the live app | All worked |
| 2026-12-31 | The owner edited and deleted the expense, logged out and entered wrong passwords | All worked; login was blocked after 5 wrong passwords |
| 2026-12-31 | The owner logged in again after the block, with three wrong MFA codes and then the right one | Worked |
| 2026-12-31 | The owner tried to save a very large amount on the live app | Error 500, which confirms E14 |
| 2026-12-31 | The owner opened and merged PR 24 | Run 11 was green: tests, deployment and live checks |
| 2026-12-31 | The owner tried the very large amount again on the live app | Clear message, 400 instead of 500 |
