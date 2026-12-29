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
9. [Labels](#labels)
10. [Project details (to be completed before submission)](#project-details-to-be-completed-before-submission)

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

All work is tracked as GitHub issues. Each required feature below is covered by at least one issue labelled `required`.

### Authentication

1. A new user can sign up with an email (or username) and password.
2. A registered user can log in and log out.
3. The session persists across page refreshes until the user logs out or it expires.
4. Signed-out visitors cannot see or reach any list data; they are redirected to the login page.
5. Login and sign-up show clear errors for wrong credentials, duplicate accounts and empty fields.

### Lists

1. A logged-in user can create a new list with a name.
2. The user can rename a list.
3. The user can delete a list, with a confirmation step.
4. The user sees all of their own lists, and only their own.

### Items

1. The user can add an item to a list.
2. The user can edit an item's text.
3. The user can mark an item as done, and mark it as not done again.
4. Done items are visibly different from open items (for example, struck through or moved to the bottom).
5. The user can delete an item.
6. Each list shows how many items are open.

### Data

1. All lists and items are stored on the server, not only in the browser.
2. A user who logs in from a different browser or device sees the same lists and items.
3. One user can never read or change another user's data, including by editing URLs or API requests.

## Technical requirements

- **Hosting:** a public HTTPS URL that judges can open without installing anything, kept up through the judging period. Any platform is allowed (for example Vercel, Netlify, Render, Railway, Fly.io or a cloud VM).
- **Stack:** the brief allows any language, framework and database. The team uses Svelte, FastAPI and PostgreSQL, with login built in FastAPI (see [PRD: Tech stack](docs/PRD.md#tech-stack)).
- **Security:** passwords are never stored in plain text; secrets and API keys are never committed to the repository; all traffic is over HTTPS.
- **Responsive:** usable on a phone screen and a desktop browser.
- **Usability:** a first-time user can sign up, create a list and tick off an item without instructions.
- **Reproducible:** another developer can run the app locally by following this README.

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

- [ ] Live URL of the deployed app
- [ ] Repository link (this repository, public)
- [ ] README covering what was built, the stack and hosting used, how to run it locally, and any known issues
- [ ] Test account (email and password) with at least one list containing a mix of done and open items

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
6. **Review.** The project manager reviews the pull request. Address any requested changes by pushing to the same branch. Once approved, the project manager merges it into `dev`.
7. **Keep your branch current.** If `dev` moves while your pull request is open, merge or rebase the latest `dev` into your branch and resolve conflicts before review.

Questions about an issue go in that issue's comments, so the discussion stays with the work.

## Branching model

| Branch | Purpose | Who merges into it |
| --- | --- | --- |
| `master` | Stable, release-ready code. The deployed app is built from this branch. | Project manager only, by merging `dev` into `master` |
| `dev` | Integration branch. All feature work lands here first and is tested together. | Project manager only, by merging approved pull requests |
| `feature/*`, `fix/*`, `docs/*` | One branch per issue, created from `dev`. | The developer assigned to the issue |

Rules:

- Nobody pushes directly to `master` or `dev`. All changes reach `dev` through a reviewed pull request.
- Only the project manager merges `dev` into `master`.
- Branch protection on `master` and `dev` requires a pull request and the project manager's approval before merging. Force pushes and branch deletion are disabled on both.
- Once the CI workflow ([#19](../../issues/19)) is running, its checks become required status checks on `dev` and `master`, so a pull request with failing checks cannot be merged.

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

## Project details (to be completed before submission)

These sections are filled in as the work is done (see the documentation issue). They form the submission README required by the brief.

### What was built

_To be completed._

### Stack

- **Frontend:** Svelte
- **Backend:** FastAPI (Python)
- **Database:** PostgreSQL
- **Authentication:** built in FastAPI: Argon2id password hashing and server-side sessions in an HttpOnly, Secure cookie

Details are in [PRD: Tech stack](docs/PRD.md#tech-stack).

### Hosting

_To be completed: platform and live URL. The host is still an open question in the PRD._

### Running locally

_To be completed: prerequisites, installation, environment variables (see `.env.example`), database setup and start commands._

### Test account

_To be completed: email and password of the seeded judging account._

### Known issues

_To be completed._
