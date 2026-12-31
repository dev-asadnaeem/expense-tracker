# Deployment Report

Phases 6 (Deploy) and 7 (Maintain). Started 2026-12-31 on branch `fix/azure-production-deployment`.

Status words: **PASS** tested and worked, **FAIL** error remains, **PENDING** needs a manual step or approval, **NOT TESTED** not checked yet.

## 1. Current position

The code and pipeline are fixed and tested on this computer. **The live app is not verified.** Azure, TiDB and GitHub settings could not be opened because those sites were not signed in.

## 2. Problems found

| # | Problem | Status |
|---|---|---|
| E1 | Workflow runs 1 and 2 failed at "Install dependencies" | PASS, fixed earlier in PR 22 |
| E2 | Run 4 was green but never checked that the app works | PENDING, fixed in code, needs a real run |
| E3 | Database connection did not verify the server certificate | PASS locally, NOT TESTED on Azure |
| E4 | `/login`, `/register`, `/expenses` opened the old pages instead of React | PASS locally |
| E5 | `FLASK_DEBUG=1` could turn on debug mode in production | PASS |
| E6 | The guessed Azure address does not exist | PENDING |
| E7 | Two required Azure settings were not in the list of configured settings | PENDING |
| E8 | Database error logs could include the user name and IP address | PASS |
| E9 | Test tools were installed in production, and README setup steps were wrong | PASS |
| E10 | `PROGRESS.md` had merge conflict markers committed in it | PASS |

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
| Result | PENDING: needs a pull request run and a merge |
| Prevention | A broken live app now makes the run fail |

### E3

| Field | Detail |
|---|---|
| Error number and date | E3, 2026-12-31 |
| Where | `server/app/db.py` |
| Error message | None: the connection would have been encrypted without checking who the server was |
| Root cause | No TLS options were passed to the database connector |
| Solution | Any database that is not on the local computer now needs a trusted certificate and a matching host name. The public CA file is in `server/certs/isrgrootx1.pem` |
| Result | PASS locally, NOT TESTED on Azure |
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
| Root cause | Not confirmed. Newer Azure apps often get an address with extra characters and the region in it |
| Solution | Copy "Default domain" from the App Service Overview page |
| Result | PENDING |
| Prevention | The pipeline uses the address Azure returns, not a guess |

### E7

| Field | Detail |
|---|---|
| Error number and date | E7, 2026-12-31 |
| Where | Azure App Service |
| Error message | None seen: Azure logs need sign-in |
| Root cause | Not confirmed. Without the build setting Azure does not install the Python packages. Without the startup command it does not know to start `run:app` |
| Solution | Check and set the values in section 5 |
| Result | PENDING |
| Prevention | The live check fails if either is missing |

### E8, E9, E10

| Field | E8 | E9 | E10 |
|---|---|---|---|
| Date and place | 2026-12-31, `db.py` | 2026-12-31, `requirements.txt`, README | 2026-12-31, `PROGRESS.md` |
| Error message | None | None | `<<<<<<< HEAD` in the file |
| Root cause | The full connector message was logged | One file served both tests and production; README had old paths | A conflict was committed unresolved |
| Solution | Log only the error type and number | Added `requirements-dev.txt`, corrected README | Removed the markers and kept both sides' content |
| Result | PASS | PASS | PASS |
| Prevention | A test checks the log text | CI installs from these files | Search for `<<<<<<<` before committing |

## 4. Files changed

| File | Change |
|---|---|
| `.github/workflows/deploy-azure.yml` | Pull request checks, real MySQL tests, clean package, Gunicorn start test, live check |
| `server/app/db.py` | Verified TLS, 10 second connection timeout, safer logging |
| `server/app/__init__.py` | Debug off and MFA key checked in production |
| `server/app/mfa.py` | Clear error for a missing or invalid MFA key |
| `server/app/routes.py` | React pages win on shared addresses; new `/health/db` |
| `server/certs/isrgrootx1.pem` | Public CA certificate |
| `server/requirements.txt`, `server/requirements-dev.txt` | Production and test packages separated |
| `server/tests/test_production.py`, `server/tests/test_integration_db.py` | New tests |
| `.env.example`, `README.md`, `PROGRESS.md`, `docs/DEMO_GUIDE.md` | Documentation |

## 5. Settings needed

**Azure App Service `Expense-Traker`** (all PENDING, not viewed)

| Where | Value |
|---|---|
| Configuration, Startup Command | `gunicorn --bind=0.0.0.0 --timeout 600 run:app` |
| Environment variables | `SCM_DO_BUILD_DURING_DEPLOYMENT` = `true` |
| Configuration, Python version | 3.12, the version used in CI |
| Configuration, HTTPS Only | On |
| Overview | Azure for Students subscription and a free or low-cost pricing tier |

The eight existing settings are all read by the app. No certificate setting is needed.

**`MFA_ENCRYPTION_KEY` must match the key that encrypted the existing users.** Those users were copied from local MySQL. If the Azure key is different, their codes cannot be checked and login will fail for them. New users are not affected.

**GitHub Secrets:** `AZURE_WEBAPP_NAME` and `AZURE_WEBAPP_PUBLISH_PROFILE`. The successful deploy step in run 4 used both.

**OIDC** is not set up. It would need an Azure identity, a federated credential for this repository's `production` environment, the Website Contributor role on the app, and three GitHub values: client ID, tenant ID and subscription ID. A student account may not be allowed to create the identity.

**TiDB firewall:** the CSV has 43 address rows. The saved rules have not been viewed. Keep the broad rule until the specific rules are saved and the live app connects. Removing it is the last step.

## 6. Database compatibility

Checked by reading `schema.sql` and every query; no change was needed. Data types, the foreign key, unique email, transactions, `DATE_FORMAT` and `LIMIT/OFFSET` are all supported by TiDB. IDs in TiDB may skip numbers, which is normal. No migration was run and no existing data was changed.

## 7. Test results

Run on Windows with Python 3.15, first with newer packages, then again with the exact production versions. CI will use Python 3.12 on Linux.

| Test | Status | Evidence |
|---|---|---|
| Existing tests before changes | PASS | 31 passed |
| All tests after changes, with local MySQL | PASS | 46 passed |
| Python dependencies, pinned versions | PASS | Installed in a temporary environment; 46 passed again |
| Flask startup | PASS | Production settings test |
| Gunicorn | NOT TESTED | Does not run on Windows; CI starts it |
| React build | PASS | `npm run build` |
| Database TLS | PASS | See below |
| Database connection with real credentials | NOT TESTED | Needs the live app |
| Registration, login, wrong password | PASS locally | Integration test |
| MFA setup, valid and invalid codes | PASS locally | Integration test with generated codes |
| MFA with a real phone on the live app | PENDING | Needs you |
| Add, edit, delete expense | PASS locally | Integration test |
| Data isolation | PASS locally | Second user got 404 |
| Dashboard | PASS locally | Totals checked |
| Production frontend, public access | NOT TESTED | Live URL not known |
| Health endpoint | PASS locally | Returned 200 |
| GitHub Actions CI (new version) | PENDING | Needs a push and pull request |
| GitHub Actions CD (new version) | PENDING | Needs a merge |

The database tests used a temporary local database, which was removed. TLS was tested against the real TiDB address with a made-up user name, so no password was used:

| Connection | Result |
|---|---|
| With our TLS settings | Certificate accepted, then the made-up user was refused |
| Without TLS | Refused by TiDB |
| Host name that does not match | Refused by our app: `CERTIFICATE_VERIFY_FAILED` |
| Unrelated CA file | Still accepted, because the connector also trusts the system's public authorities and TiDB's certificate comes from one of them |

## 8. Phases and submission

| Item | Status |
|---|---|
| Phase 6: Deploy | PENDING |
| Phase 7: Maintain, two issues and one fix after go-live | PENDING, nothing logged yet |
| Repository link | PASS, the repository is public |
| Live Azure URL | PENDING |
| README | PENDING, live URL to be added |
| Demo script | PASS, see `DEMO_GUIDE.md` |

### Weaknesses seen in code review, before go-live

These are not fixed. They were found before go-live, so an issue about them must say so.

- Wrong MFA codes have no attempt limit.
- The login attempt counter is in memory, so a restart clears it.
- The API does not check maximum lengths or amounts, so a very large amount would probably return error 500.

## 9. Summary

**Works:** backend, frontend build, MFA, data isolation and verified TLS on this computer.

**Not proven:** anything on the live Azure app, and the new pipeline on GitHub.

**Manual steps left:**

1. Sign in to Azure, TiDB Cloud and GitHub so the settings can be checked.
2. Approve pushing the branch and opening the pull request.
3. Set the Azure values in section 5 before merging.
4. Approve the merge to `main`.
5. Test sign-up and MFA on the live site with your phone.
6. After the live app connects, remove the broad TiDB rule.
7. Log two real findings from the live app and fix one.

## 10. Action log

| Date | Action | Result |
|---|---|---|
| 2026-12-31 | Checked branches, status, commits and stash | `main` matched GitHub. One stash and one stray untracked file were left alone |
| 2026-12-31 | Searched the history for secret values and secret files | Only placeholders found |
| 2026-12-31 | Read all code, tests, documents, workflow runs, issues and pull requests | Problems in section 2 |
| 2026-12-31 | Opened Azure and TiDB in the browser | Sign-in pages, no settings viewed or changed |
| 2026-12-31 | Checked the CA file | ISRG Root X1, valid to 2035, no private key |
| 2026-12-31 | Changed the files in section 4 and ran the tests | Section 7 |
