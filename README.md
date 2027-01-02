# Warm-Up

Team warm-up project for the ATF AI Challenge (Stage 4: Team warmup). The goal is to build and deploy a to-do list web app with user accounts, from an empty repository to a live public HTTPS URL that works for real users.

The product is deliberately simple. It is judged on how well it is built, secured and shipped, not on the number of features.

**ATF deadline:** 2 January 2027, 10:24 UTC. **Team target (PRD):** 31 December 2026.

> **Read the [PRD](docs/PRD.md) before you start.** It is the team's agreed plan: the stack, database tables, API endpoints, error codes, build order and the extras we are building. Every issue links to the PRD sections it depends on. The organisers' [ATF brief](https://docs.google.com/document/d/1K1d0M4CAGJPE7cC6kz0zIwJjwKbTID6myBD7BNDvBkI/edit) is the source of the requirements, and submissions go through the [ATF build challenge](https://build.atfchallenge.org) portal.

## Contents

1. [Scope](#scope)
2. [References](#references)
3. [Required features](#required-features)
4. [Technical requirements](#technical-requirements)
5. [Stretch goals](#stretch-goals)
6. [Submission deliverables](#submission-deliverables)
7. [How we work](#how-we-work)
8. [Branching model](#branching-model)
9. [Continuous integration](#continuous-integration)
10. [Releases](#releases)
11. [Labels](#labels)
12. [Project details](#project-details)

## Scope

Signed-up users manage their own to-do lists. Each list holds items that can be added, edited, marked done or not done, and deleted. All data is stored on the server and is private to the user who created it.

Every item in [Required features](#required-features) must work **on the live URL**. A feature that exists in code but does not work on the deployed app counts as missing.

## References

| Document | Purpose |
| --- | --- |
| [Product requirements document (PRD)](docs/PRD.md) | The team's agreed plan and the main reference for development: requirement IDs, stack, database tables, API endpoints, errors, build order and the extras we are building. Refer to it for every issue. |
| [Warm-up exercise brief: To-Do List Web App](https://docs.google.com/document/d/1K1d0M4CAGJPE7cC6kz0zIwJjwKbTID6myBD7BNDvBkI/edit) | Official ATF brief from the organisers. Source of every requirement, stretch goal and deliverable. |
| [ATF build challenge](https://build.atfchallenge.org) | Challenge portal where the live URL and repository are submitted. |

If the PRD or this README disagrees with the brief on a requirement, the brief takes precedence.

## Required features

All core requirements come from the brief and carry the PRD's IDs, which are used in issue and pull request titles. Every row must work on the live URL. Full acceptance criteria are in [PRD: Core requirements](docs/PRD.md#core-requirements).

| PRD ID | Requirement | Done when | Issues |
| --- | --- | --- | --- |
| AUTH-1 | Sign up | A new user can register with an email and a password | [#3](../../issues/3), [#4](../../issues/4) |
| AUTH-2 | Log in and log out | Login opens the user's lists; logout ends the session | [#3](../../issues/3), [#4](../../issues/4) |
| AUTH-3 | Persistent session | Refreshing the page keeps the user logged in | [#3](../../issues/3), [#5](../../issues/5) |
| AUTH-4 | Protected pages | A signed-out visitor is redirected to login | [#5](../../issues/5) |
| AUTH-5 | Clear errors | Bad credentials, duplicate accounts and empty fields each show a clear message | [#3](../../issues/3), [#4](../../issues/4) |
| LIST-1 | Create and rename lists | The change is still there after a refresh | [#6](../../issues/6), [#7](../../issues/7) |
| LIST-2 | Delete a list | The app asks for confirmation first | [#6](../../issues/6), [#7](../../issues/7) |
| LIST-3 | Private lists | Users see only their own lists (SHARE-1 adds lists shared with them) | [#6](../../issues/6), [#10](../../issues/10) |
| ITEM-1 | Add, edit and delete items | Each change is still there after a refresh | [#8](../../issues/8), [#9](../../issues/9) |
| ITEM-2 | Mark done or not done | It works both ways, and done items look different | [#8](../../issues/8), [#9](../../issues/9) |
| ITEM-3 | Open-item count | Each list shows how many items are not done | [#6](../../issues/6), [#9](../../issues/9) |
| DATA-1 | Server-side storage | The same account shows the same data in another browser or device | [#17](../../issues/17), [#11](../../issues/11) |
| DATA-2 | Data isolation | Changing an ID in a URL or API call never exposes or alters another user's data | [#10](../../issues/10) |

## Technical requirements

| PRD ID | Requirement | Issues |
| --- | --- | --- |
| TECH-1 | The app runs at a public HTTPS URL with nothing to install, and stays up through judging | [#11](../../issues/11) |
| TECH-2 | Passwords are hashed (Argon2id), never stored as plain text | [#3](../../issues/3) |
| TECH-3 | Secrets stay out of the repository, including its commit history | [#1](../../issues/1), [#11](../../issues/11) |
| TECH-4 | Every screen works on phone and desktop | [#2](../../issues/2), [#12](../../issues/12) |
| TECH-5 | Someone new can run the app locally by following this README | [#1](../../issues/1), [#2](../../issues/2) |

The brief also requires that a first-time user can sign up, create a list and tick off an item without instructions. The stack is Svelte, FastAPI and PostgreSQL, with login built in FastAPI (see [PRD: Tech stack](docs/PRD.md#tech-stack)).

## Stretch goals

The brief lists these as optional. The team's selection is recorded in the [PRD](docs/PRD.md#extra-features), and each selected goal has its own issue labelled `stretch goal`. Issues also labelled `must-have` are treated as required by the team.

Extras start only after every core requirement passes on the live URL ([#18](../../issues/18)). CI-1 is the exception: it is built in Milestone 1 so every core pull request is checked. The order below is the PRD's build order and cut list: if time runs short, drop from the bottom.

| PRD ID | Feature | Issue | Status |
| --- | --- | --- | --- |
| CI-1 | Automated tests on every push and pull request (GitHub Actions) | [#19](../../issues/19) | Selected, must-have, Milestone 1 |
| UI-1 | Dark mode | [#20](../../issues/20) | Selected |
| FILTER-1 | All, Open and Done filters, with "clear completed" | [#21](../../issues/21) | Selected |
| DUE-1 | Due dates, with overdue items highlighted | [#22](../../issues/22) | Selected |
| ORDER-1 | Drag-and-drop reordering | [#23](../../issues/23) | Selected |
| AUTH-6 | Google sign-in | [#24](../../issues/24) | Selected, must-have |
| AUTH-6 | Password reset by email | [#25](../../issues/25) | Selected |
| SHARE-1 | Share a list with another user | [#26](../../issues/26) | Selected, lowest priority |
| — | Accessibility: full keyboard use and screen-reader labels | — | Not selected |

## Submission deliverables

The project manager submits all four items before the deadline. A submission without a live URL is not judged.

- [ ] Live URL of the deployed app ([#11](../../issues/11))
- [ ] Repository link (this repository, public)
- [ ] README covering what was built, the stack and hosting used, how to run it locally, and any known issues (see [Project details](#project-details))
- [ ] Test account (email and password) with at least one list containing a mix of done and open items ([#14](../../issues/14))

The final check and submission are tracked in [#15](../../issues/15).

Optional: a demo video of no more than three minutes walking through the app.

## How we work

The project manager (@smurftyy) owns this repository, assigns issues, reviews every pull request and controls all merges.

1. **Pick an issue.** Open the [Issues](../../issues) tab and choose an open, unassigned issue. Filter by your role label (`backend`, `frontend`, `devops`, `qa`, `documentation`). Each issue lists the work, the acceptance criteria, the role it needs and the PRD sections to read.
2. **Claim it.** Comment on the issue, for example: `I'd like to work on this.` Do not start until the project manager has assigned the issue to you. One person per issue unless the issue says otherwise.
3. **Branch off `dev`.** Always start from the latest `dev`:
   ```bash
   git checkout dev
   git pull origin dev
   git checkout -b feature/<issue-number>-<short-name>
   ```
   Use `feature/` for new work, `fix/` for bug fixes and `docs/` for documentation, for example `feature/4-auth-api` or `fix/12-open-count`.
4. **Commit in small, clear steps.** Write commit messages in the imperative mood, for example `Add sign-up endpoint`. Never commit secrets; use a local `.env` file (git-ignored) and document every variable in `.env.example`.
5. **Open a pull request into `dev`.** Set the base branch to `dev`, not `master`. Start the title with the PRD IDs it covers (for example `AUTH-1 to AUTH-3: Add sign-up and login endpoints`), put `Closes #<issue-number>` in the description so the issue links to the pull request, and complete the pull request checklist.
6. **Review.** Codex posts an automated review and the project manager reviews the pull request. Address any requested changes by pushing to the same branch. When it is ready, the project manager merges it into `dev`.
7. **Keep your branch current.** If `dev` moves while your pull request is open, merge or rebase the latest `dev` into your branch and resolve conflicts before review.

Questions about an issue go in that issue's comments, so the discussion stays with the work.

## Branching model

| Branch | Purpose | Who merges into it |
| --- | --- | --- |
| `master` | Stable, release-ready code. The deployed app is built from this branch. | Project manager only, by merging `dev` into `master` |
| `dev` | Integration branch. All feature work lands here first and is tested together. | Project manager only, by merging reviewed pull requests (no formal approval required) |
| `feature/*`, `fix/*`, `docs/*` | One branch per issue, created from `dev`. | The developer assigned to the issue |

Rules:

- Nobody pushes directly to `master` or `dev`. All changes reach `dev` through a reviewed pull request.
- Only the project manager merges `dev` into `master`.
- Branch protection on `master` requires a pull request and the project manager's approval before merging. Branch protection on `dev` requires a pull request but no approval. Force pushes and branch deletion are disabled on both.
- Once the CI workflow ([#19](../../issues/19)) is running, its checks become required status checks on `dev` and `master`, so a pull request with failing checks cannot be merged.

## Continuous integration

The workflow in [`.github/workflows/ci.yml`](.github/workflows/ci.yml) ([#19](../../issues/19)) runs on every push and pull request to `dev` and `master`. It has two jobs:

| Job | Runs in | Steps |
| --- | --- | --- |
| `Backend` | `backend/` | Install `requirements.txt` and `requirements-dev.txt`, `ruff check .`, `mypy .`, `alembic upgrade head` (if `alembic.ini` exists), `pytest` against a PostgreSQL 17 service container |
| `Frontend` | `frontend/` | `npm ci`, `npm run lint`, `npm run check` and `npm run test` (if those scripts exist), `npm run build` |

Each job skips its steps and passes until its folder exists, so pull requests made before [#1](../../issues/1) and [#2](../../issues/2) are merged are not blocked.

What the code must provide for CI to pass:

- **Backend:** `requirements.txt` for runtime dependencies and `requirements-dev.txt` containing at least `ruff`, `mypy` and `pytest`. Tests read the database from the `DATABASE_URL` environment variable; CI sets it to an empty PostgreSQL 17 database. If pytest finds no tests, the job passes with a warning; add tests with your feature.
- **Frontend:** a committed `package-lock.json` and a `build` script in `package.json`. Add `lint`, `check` (for example `svelte-check`) and `test` scripts and CI runs them too. The `test` script must exit when the tests finish (for example `vitest --run`), not stay in watch mode.
- Run the same commands locally before opening a pull request.

Once the workflow has run, the project manager adds `Backend` and `Frontend` as required status checks on `dev` and `master`, so a pull request with failing checks cannot be merged.

## Releases

A release is a pull request from `dev` into `master`. `master` is what gets deployed, so releases are deliberate.

- **Who:** only the project manager opens and merges release pull requests.
- **When:** at the end of each milestone, before the final submission ([#15](../../issues/15)), or when the project manager decides a tested set of changes should go live.
- **Title:** `Release: dev into master, <milestone or date>`, for example `Release: dev into master, Milestone 1`.
- **Template:** open the release from [this link](https://github.com/smurftyy/warmup/compare/master...dev?quick_pull=1&template=release.md), which fills in the release template from `.github/PULL_REQUEST_TEMPLATE/release.md`. Feature pull requests into `dev` keep using the default template in `.github/pull_request_template.md`.
- **Before merging:** CI passes on the latest `dev` commit and every pull request in the release has been reviewed. After merging, deploy from `master` and run a smoke test on the live URL.
- **Merge method:** merge releases with **Create a merge commit**, never squash, so `dev`'s commits become part of `master`'s history and the next release has no conflicts. Feature pull requests into `dev` may be squash-merged.

## Labels

| Label | Meaning |
| --- | --- |
| `backend` | Server, API, database or authentication logic |
| `frontend` | User interface, client-side routing and styling |
| `devops` | Hosting, deployment, environment configuration |
| `qa` | Testing and verification against the brief |
| `documentation` | README and other documentation |
| `required` | Required by the brief; must work on the live URL |
| `stretch goal` | Optional feature in the brief, selected by the team in the PRD |
| `must-have` | Optional in the brief, but treated as required by the team |
| `area: setup`, `area: auth`, `area: lists`, `area: items`, `area: security` | Part of the app the issue touches |

## Project details

This section is the submission README required by the brief. Parts that depend on code or hosting that do not exist yet are marked _pending_ and are filled in as the linked issues are merged.

### What was built

_Pending: this describes the product as planned in the PRD. Confirm it against the live app before submission._

A to-do list web app with user accounts. A user signs up with an email and password, creates named lists, adds items, ticks them off and sees how many items are still open. All data is stored on the server and is private to its owner, so the same account shows the same lists on any device.

Extras selected in the PRD, in build order: automated tests on every push (CI-1), dark mode (UI-1), All, Open and Done filters with clear completed (FILTER-1), due dates with overdue highlighting (DUE-1), drag-and-drop reordering (ORDER-1), Google sign-in and password reset (AUTH-6), and list sharing (SHARE-1). Update this paragraph at submission to list only the extras that shipped.

### Stack

| Layer | Technology | Responsible for |
| --- | --- | --- |
| Frontend | Svelte | Screens, form errors, responsive layout, filters, drag and drop, dark mode |
| Backend | FastAPI (Python) | Login, sessions, access checks, list and item endpoints |
| Database | PostgreSQL | Users, sessions, lists, items and list shares |

- The browser talks only to the API, and only the API talks to the database.
- Login is built in FastAPI without a managed auth service: Argon2id password hashing, and server-side sessions stored in PostgreSQL with only a hash of the session token. The token is kept in an HttpOnly, Secure, SameSite=Lax cookie.
- The API contract is in [PRD: API endpoints](docs/PRD.md#api-endpoints). When the backend runs, FastAPI serves interactive API docs at `/docs`.
- The schema is in [PRD: Database tables](docs/PRD.md#database-tables).

### Hosting

_Pending: the host is an open question in the [PRD](docs/PRD.md#open-questions); the deployment is tracked in [#11](../../issues/11)._ Production is deployed from `master`. The frontend and API should be served from the same site so the SameSite=Lax session cookie works; if they are not, the cookie and CORS settings used must be documented here.

- **Backend settings in production:** set `FRONTEND_ORIGIN` to the live URL, and keep `SESSION_COOKIE_SECURE` as `true`.
- **Behind a proxy or load balancer:** failed logins are limited per IP address, so the API must see visitors' real addresses. Set uvicorn's `FORWARDED_ALLOW_IPS` to the proxy's address. Without it, every visitor appears to share one address, and a few people's mistakes can block login for everyone. Avoid `*` unless the proxy replaces any `X-Forwarded-For` header that visitors send.
- **Live URL:** _pending_

### Running locally

#### Prerequisites

- Python 3.12 or newer and pip (backend); CI uses Python 3.13
- Node.js 22.17 or newer and npm (frontend); CI uses Node.js 24
- PostgreSQL (local install or a container); CI uses PostgreSQL 17

Frontend package versions are pinned in `frontend/package-lock.json`. Backend versions are pinned in `backend/requirements.txt` and `backend/requirements-dev.txt`.

#### Environment variables

The backend reads `backend/.env`, copied from `backend/.env.example`. Variables set in the environment take precedence. Never commit `.env`. Rows without a variable name are _pending_: the linked issue adds the variable here and to `.env.example`.

| Purpose | Needed by |
| --- | --- |
| PostgreSQL connection string: `DATABASE_URL`, required | Backend ([#1](../../issues/1), [#17](../../issues/17)) |
| Session lifetime and cookie settings: `SESSION_DAYS` (default 30) and `SESSION_COOKIE_SECURE` (default `true`) | Login ([#3](../../issues/3)) |
| Allowed frontend origin, for rejecting cross-origin state-changing requests: `FRONTEND_ORIGIN` (default `http://localhost:5173`) | Login ([#3](../../issues/3)) |
| API base URL used by the frontend: `VITE_API_BASE_URL`, optional, defaults to `/api` (see `frontend/.env.example`) | Frontend ([#2](../../issues/2)) |
| Google OAuth client ID and secret | Google sign-in ([#24](../../issues/24)) |
| Transactional email service key and sender address | Password reset ([#25](../../issues/25)) |

#### Steps

**Database and backend**

Start PostgreSQL with a database named `todo`. With Docker:

```bash
docker run --name warmup-db -e POSTGRES_PASSWORD=change-me -e POSTGRES_DB=todo -p 5432:5432 -d postgres:17
```

Create a virtual environment:

```bash
cd backend
python -m venv .venv
```

Activate it with `source .venv/bin/activate` on macOS or Linux, or `.venv\Scripts\Activate.ps1` in Windows PowerShell. Then install the dependencies and create your `.env`:

```bash
pip install -r requirements-dev.txt
cp .env.example .env
```

The values in `.env.example` match the Docker command above. Change `DATABASE_URL` if your database is different.

Create the database tables. Run this again whenever you pull new migrations:

```bash
alembic upgrade head
```

Start the API:

```bash
uvicorn app.main:app --reload
```

Check that <http://localhost:8000/api/health> returns `{"status":"ok"}`. The interactive API docs are at <http://localhost:8000/docs>.

Before opening a pull request, run the checks from `backend/`. The tests need the database to be running with its migrations applied, and they undo their own changes:

```bash
ruff check .
mypy .
pytest
```

To change the tables, edit `backend/app/models.py`, then create a migration and check the generated file before you run it:

```bash
alembic revision --autogenerate -m "Describe the change"
```

Autogenerate does not pick up changes to check constraints, so add those by hand.

**Frontend**

Install the dependencies once:

```bash
cd frontend
npm ci
```

Start the app, then open <http://localhost:5173>:

```bash
npm run dev
```

The development server forwards requests for `/api` to the backend at `http://localhost:8000`. The pages open without the backend running, but API requests fail. To use a different API address, copy `frontend/.env.example` to `frontend/.env` and change `VITE_API_BASE_URL`.

Before opening a pull request, run the checks from `frontend/`:

```bash
npm run lint
npm run check
npm test
npm run build
```

CI runs the same commands ([#19](../../issues/19), [#35](../../issues/35)). The build is written to `frontend/build/`. It is a single-page app, so the host must serve `index.html` for any path that is not a file.

### Test account

_Pending: created on the live app in [#14](../../issues/14). The password is shared with the judges through the submission form, not in this repository._

### Known issues

None recorded yet. Add any feature that does not work, or works with limits, before submission.
