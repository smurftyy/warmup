# PRD: To-Do List Web App

We are building a to-do list web app with user accounts and shipping it to a public URL. Judges score how well it is built, secured and shipped, not how many features it has, so the core comes first and our seven extras follow.

**Submission deadline:** Dec 31, 2026

## Goals and scope

A first-time user can sign up, make a list and tick off an item on a phone or desktop, without instructions.

- **Core:** accounts, lists, items and private server-side data. All of it is required by the [challenge brief](https://docs.google.com/document/d/1K1d0M4CAGJPE7cC6kz0zIwJjwKbTID6myBD7BNDvBkI/edit).
- **Extras we agreed:** automated tests on every push, dark mode, filters with clear completed, due dates, drag-and-drop reordering, Google sign-in and password reset, and list sharing.
- **Out of scope:** the brief's optional accessibility goal, which we did not pick.

The brief says extras come only after the core works, so no extra starts until every core requirement passes on the live URL. The one exception is CI (CI-1), which starts in Milestone 1 because it protects the core work.

## Core requirements

Every row must pass before submission. Use the IDs in GitHub issues and pull requests.

| ID     | Requirement                | Done when                                                                       |
|--------|----------------------------|---------------------------------------------------------------------------------|
| AUTH-1 | Sign up                    | A new user can register with an email and a password                            |
| AUTH-2 | Log in and log out         | Login opens the user's lists; logout ends the session                           |
| AUTH-3 | Persistent session         | Refreshing the page keeps the user logged in                                    |
| AUTH-4 | Protected pages            | A signed-out visitor is redirected to login                                     |
| AUTH-5 | Clear errors               | Bad credentials, duplicate accounts and empty fields each show a clear message  |
| LIST-1 | Create and rename lists    | The change is still there after a refresh                                       |
| LIST-2 | Delete a list              | The app asks for confirmation first                                             |
| LIST-3 | Private lists              | Users see only their own lists (SHARE-1 adds lists shared with them)            |
| ITEM-1 | Add, edit and delete items | Each change is still there after a refresh                                      |
| ITEM-2 | Mark done or not done      | It works both ways, and done items look different                               |
| ITEM-3 | Open-item count            | Each list shows how many items are not done                                     |
| DATA-1 | Server-side storage        | The same account shows the same data in another browser or device               |
| DATA-2 | Data isolation             | Changing an ID in a URL or API call never exposes or alters another user's data |

## Extra features

The brief names these features but not their details, so we wrote the acceptance criteria below. List sharing is agreed; the rest are proposals for the team to confirm.

### CI-1: Automated tests on every push

- Every push and pull request runs the tests in GitHub Actions.
- Tests cover sign-up, login, list and item changes, and data isolation (DATA-2).
- A pull request with failing tests cannot be merged.

### FILTER-1: Filters and clear completed

- A list can show All, Open or Done items, and All is the default.
- "Clear completed" asks for confirmation, then deletes every done item in that list.
- The button is hidden or disabled when nothing is done.

### DUE-1: Due dates

- An item can have a due date, which the user can change or remove.
- An open item is overdue from the day after its due date, in the user's own time zone.
- Overdue items are highlighted with color and a text label. Done items are never overdue.

### ORDER-1: Drag-and-drop reordering

- Users drag items into a new order, and the order survives a refresh.
- Dragging works by touch on a phone; move up and move down buttons are the fallback.
- Reordering is available only in the All view, because the other views hide some items.
- New items go to the bottom of the list.

### AUTH-6: Google sign-in and password reset

We build both: Google sign-in first ([#24]), then password reset by email ([#25]).

- **Password reset by email:** the user gets a single-use link that expires. The page shows the same message whether or not the account exists.
- **Google sign-in:** the user signs in without a password. If the email already has an account, the app does not create a duplicate.

### UI-1: Dark mode

- The app follows the device setting on first visit, and a toggle overrides it.
- The choice survives a refresh.
- Text, errors and done items stay readable in both themes.

### SHARE-1: Share a list with another user

This is the lowest-priority extra. We build it last and cut it first.

- An owner shares a list by entering the email of an existing user.
- The list then appears in that user's account, marked as shared.
- The owner can remove access, and it stops working immediately.
- Sharing with yourself, or twice with the same person, shows a clear message.

## Sharing permissions

Sharing is the riskiest extra because it changes the core privacy rule. Access goes from "only the owner" to "the owner, or someone the owner shared with", and the server must check this on every request.

| Action                                    | Owner | Collaborator | Anyone else |
|-------------------------------------------|-------|--------------|-------------|
| View the list and its items               | Yes   | Yes          | No          |
| Add, edit, tick, reorder and delete items | Yes   | Yes          | No          |
| Rename the list                           | Yes   | No           | No          |
| Delete the list                           | Yes   | No           | No          |
| Share or remove access                    | Yes   | No           | No          |

The team has agreed this split. Putting the access check in one shared function from the start means sharing changes one place, not every endpoint.

## Tech stack

The app has a Svelte frontend, a FastAPI backend and a PostgreSQL database. The browser talks only to the API, and only the API talks to the database.

| Layer    | Choice           | Responsible for                                                            |
|----------|------------------|----------------------------------------------------------------------------|
| Frontend | Svelte           | Screens, form errors, responsive layout, filters, drag and drop, dark mode |
| Backend  | FastAPI (Python) | Login, sessions, access checks, list and item endpoints                    |
| Database | PostgreSQL       | Users, sessions, lists, items and list shares                              |

- **Shared contract:** FastAPI generates API docs at /docs. Agree the endpoints there first so frontend and backend can work in parallel.
- **Access checks:** these live in FastAPI. Hiding a button in Svelte does not protect data.
- **Sessions (proposed):** keep the session in an HttpOnly, Secure cookie, not in browser local storage. Serving the frontend and API from the same site makes this simpler.

### Login

We are building login ourselves in FastAPI, without a managed auth service. The brief requires hashed passwords and persistent sessions; the details below are proposals.

- **Passwords:** hash with Argon2id through a maintained library. Never write our own hashing, and never log passwords.
- **Sessions:** store them in PostgreSQL with an expiry date, so logout ends the session on the server.
- **Cross-site requests:** set the cookie to SameSite=Lax and reject state-changing requests from other origins.
- **Repeated attempts:** limit failed logins per account (10 in 15 minutes) and per IP address (50 in 15 minutes).
- **Passwords must have 8 to 128 characters.**
- **Login errors:** show the same message for a wrong password and an unknown account.

## Database tables

Five tables cover the core app and list sharing, and a sixth limits failed logins. Deleting a list also deletes its items and shares.

```sql
CREATE TABLE users (
id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
email text NOT NULL UNIQUE CHECK (email = lower(email)),
password_hash text,
created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE sessions (
token_hash text PRIMARY KEY,
user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
expires_at timestamptz NOT NULL,
created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE lists (
id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
owner_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
name text NOT NULL CHECK (length(trim(name)) BETWEEN 1 AND 100),
created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE items (
id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
list_id uuid NOT NULL REFERENCES lists(id) ON DELETE CASCADE,
text text NOT NULL CHECK (length(trim(text)) BETWEEN 1 AND 500),
is_done boolean NOT NULL DEFAULT false,
due_date date,
position integer NOT NULL DEFAULT 0,
created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE list_shares (
list_id uuid NOT NULL REFERENCES lists(id) ON DELETE CASCADE,
user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
created_at timestamptz NOT NULL DEFAULT now(),
PRIMARY KEY (list_id, user_id)
);

CREATE TABLE login_attempts (
id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
email text NOT NULL,
ip text NOT NULL,
created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX ON sessions (user_id);
CREATE INDEX ON lists (owner_id);
CREATE INDEX ON items (list_id);
CREATE INDEX ON list_shares (user_id);
CREATE INDEX ON login_attempts (email);
CREATE INDEX ON login_attempts (ip);
```

- **Emails:** the API must lowercase an email before saving it or looking it up.
- **Accounts without a password:** `password_hash` is null for a user who has only signed in with Google ([#24]). Password login must treat these accounts like a wrong password.
- **Sessions:** the cookie holds a random token, and the database stores only its hash.
- **Login attempts:** each row is a failed login. Rows older than 15 minutes are deleted at the next login attempt.
- **Open-item count:** calculate it when lists are read; do not store it.
- **Item order:** sort by position, then created_at. A new item gets the highest position in its list plus one.
- **Overdue:** the browser works this out from due_date, because the server does not know the user's time zone.
- **Password reset:** if we build it, it needs one more table for hashed, expiring, single-use tokens.

## API endpoints

All endpoints send and receive JSON, except the Google sign-in routes, which redirect the browser. Everything except sign-up, login, the Google sign-in routes and the password reset routes needs a valid session cookie; logout always succeeds.

| Method and path                              | Send                                  | Success                     | Who can use it      |
|----------------------------------------------|---------------------------------------|-----------------------------|---------------------|
| POST /api/auth/signup                        | email, password                       | 201, user; also logs in     | Anyone              |
| POST /api/auth/login                         | email, password                       | 200, user                   | Anyone              |
| POST /api/auth/logout                        | Nothing                               | 204                         | Anyone              |
| GET /api/auth/me                             | Nothing                               | 200, user                   | Logged-in user      |
| GET /api/lists                               | Nothing                               | 200, owned and shared lists | Logged-in user      |
| POST /api/lists                              | name                                  | 201, list                   | Logged-in user      |
| GET /api/lists/{list_id}                     | Nothing                               | 200, list with items        | Owner, collaborator |
| PATCH /api/lists/{list_id}                   | name                                  | 200, list                   | Owner               |
| DELETE /api/lists/{list_id}                  | Nothing                               | 204                         | Owner               |
| POST /api/lists/{list_id}/items              | text, optional due_date               | 201, item                   | Owner, collaborator |
| PATCH /api/items/{item_id}                   | Any of text, is_done, due_date        | 200, item                   | Owner, collaborator |
| DELETE /api/items/{item_id}                  | Nothing                               | 204                         | Owner, collaborator |
| PUT /api/lists/{list_id}/items/order         | item_ids, every item in its new order | 204                         | Owner, collaborator |
| DELETE /api/lists/{list_id}/items/completed  | Nothing                               | 204                         | Owner, collaborator |
| GET /api/lists/{list_id}/shares              | Nothing                               | 200, people with access     | Owner               |
| POST /api/lists/{list_id}/shares             | email                                 | 201, person added           | Owner               |
| DELETE /api/lists/{list_id}/shares/{user_id} | Nothing                               | 204                         | Owner               |
| GET /api/auth/google/start | Nothing | 302, redirect to Google | Anyone |
| GET /api/auth/google/callback | code and state from Google | 302, redirect to the lists screen; also logs in | Anyone |
| POST /api/auth/password-reset/request | email | 202, the same response whether or not the account exists | Anyone |
| POST /api/auth/password-reset/confirm | token, new password | 204; the token is used up | Anyone with a valid token |

The three shares endpoints belong to SHARE-1, the lowest-priority extra, so build them last. The four AUTH-6 routes are proposed: Google sign-in ([#24]) and password reset ([#25]) confirm or adjust them in their pull requests and update this table.

- **Filters:** these need no endpoint. The frontend filters the items it already has.
- **Removing a due date:** send due_date as null. The backend must treat a missing field as "no change".
- **Reordering:** the server saves all positions in one transaction, and rejects the request if the IDs do not match the list's items.

### Response shapes

```json
{
"user": { "id": "uuid", "email": "ada@example.com" },
"list": { "id": "uuid", "name": "Groceries", "role": "owner", "open_count": 2 },
"item": { "id": "uuid", "list_id": "uuid", "text": "Milk", "is_done": false,
"due_date": "2026-12-31", "position": 0 }
}
```

Each endpoint returns the object itself, without the outer key. role is owner or collaborator, so the frontend knows which buttons to show.

`GET /api/lists` returns an array of list objects, oldest first. `GET /api/lists/{list_id}` returns one list object with an extra `items` array, already in display order:

```json
{
  "id": "uuid", "name": "Groceries", "role": "owner", "open_count": 1,
  "items": [
    { "id": "uuid", "list_id": "uuid", "text": "Milk", "is_done": false, "due_date": "2026-12-31", "position": 0 },
    { "id": "uuid", "list_id": "uuid", "text": "Bread", "is_done": true, "due_date": null, "position": 1 }
  ]
}
```

### Errors

| Status | Meaning                                                                                                                              |
|--------|--------------------------------------------------------------------------------------------------------------------------------------|
| 400    | The owner tried to share a list with themselves; a reset token is invalid, expired or already used; or the Google sign-in state check failed |
| 401    | Not logged in, or wrong email or password                                                                                            |
| 403    | A collaborator tried an owner-only action, or a request to change data came from another site                                                                                            |
| 404    | The list or item does not exist or the user has no access; or no account has that email when sharing                                 |
| 409    | The email is already registered, the list is already shared with that person, or the list's items changed before a reorder was saved |
| 422    | A field is empty, too long or invalid                                                                                                |
| 429    | Too many failed logins                                                                                                               |

- **Never return 403 to a stranger:** a 404 avoids confirming that someone else's list exists.
- **Two error formats:** by default, FastAPI returns detail as text for errors we raise and as a list for 422. The frontend must handle both.

## Technical and security requirements

The brief requires the following, whatever the stack or host:

- **TECH-1:** The app runs at a public HTTPS URL with nothing to install.
- **TECH-2:** Passwords are hashed, never stored as plain text.
- **TECH-3:** Secrets stay out of the repo, including its commit history.
- **TECH-4:** Every screen works on phone and desktop.
- **TECH-5:** Someone new can run the app locally by following the README.

## Build order and GitHub issues

Each heading is a milestone, and each row links to its GitHub issue in this repository. The acceptance criteria are in each issue. Owners and status live in GitHub, not here.

### Schedule to the deadline

This is a proposed plan. The core must be live by midday on December 31, or the extras are dropped.

| When | Issues | Finished when |
|------|--------|---------------|
| Tue Dec 29, evening | [#1], [#2], [#17], [#11], [#19] | Skeleton is live at a public URL, CI runs on every pull request and API endpoints are agreed |
| Wed Dec 30 | [#3], [#4], [#5], [#10], [#6], [#7], [#8], [#9] | Accounts, lists and items work on the live URL |
| Thu Dec 31, morning | [#12], [#18], [#13], [#14] | Core passes on phone and desktop; README and test account are ready |
| Thu Dec 31, afternoon | [#20], [#21], [#22], [#23], [#24], [#25], [#26], in that order | Each extra is live and tested before the next one starts |
| Thu Dec 31, early evening | [#15] | Changes stop, final check passes and we submit |

Six extras are unlikely to fit in one afternoon, so treat this order as the cut list and drop from the end. Dark mode and filters come first because they carry the least risk. List sharing comes last. CI (CI-1) was moved into Milestone 1 so that every core pull request is checked from the start.

### Milestone 1: Foundation

| Issue | Covers | Depends on |
|-------|--------|------------|
| [#1] Set up the FastAPI backend skeleton and an example environment file | TECH-3, TECH-5 | None |
| [#2] Set up the Svelte frontend skeleton | TECH-4, TECH-5 | None |
| [#17] Create the PostgreSQL tables and migrations for users, sessions, lists, items (with due date and position) and list shares | DATA-1 | [#1] |
| [#11] Deploy the frontend, API and database, with the app at a public HTTPS URL | TECH-1 | [#1], [#2] |
| [#19] Run tests on every push with GitHub Actions | CI-1 | [#1], [#2] |

### Milestone 2: Core app

| Issue | Covers | Depends on |
|-------|--------|------------|
| [#3] Build sign-up, login, logout, password hashing, sessions and login limits | AUTH-1 to AUTH-3, AUTH-5, TECH-2 | [#17] |
| [#4] Build the sign-up and login pages with form errors | AUTH-1, AUTH-2, AUTH-5 | [#2], [#3] |
| [#5] Add login redirects and session restore | AUTH-3, AUTH-4 | [#3], [#4] |
| [#10] Add the shared server-side access check | LIST-3, DATA-2 | [#3] |
| [#6] Build the list endpoints | LIST-1 to LIST-3, ITEM-3 | [#10] |
| [#7] Build the lists screen | LIST-1, LIST-2, ITEM-3 | [#5], [#6] |
| [#8] Build the item endpoints | ITEM-1, ITEM-2 | [#6] |
| [#9] Build the list screen with items, done state and open count | ITEM-1 to ITEM-3 | [#7], [#8] |
| [#12] Make every screen responsive | TECH-4 | [#7], [#9] |
| [#18] Test the full core on the live URL with two accounts | All core IDs | [#11], [#12] |

### Milestone 3: Extras

| Issue | Covers | Depends on |
|-------|--------|------------|
| [#20] Add dark mode | UI-1 | [#18] |
| [#21] Add All, Open and Done filters and clear completed | FILTER-1 | [#18] |
| [#22] Add due dates and overdue highlighting | DUE-1 | [#18] |
| [#23] Add drag-and-drop reordering | ORDER-1 | [#18] |
| [#24] Add Google sign-in | AUTH-6 | [#18] |
| [#25] Add password reset by email | AUTH-6 | [#18] |
| [#26] Share a list and remove access | SHARE-1 | [#18], [#19] |

Milestone 3 is listed in build order. If time runs short, cut from the bottom of Milestone 3 and never from Milestone 2.

### Milestone 4: Submission

| Issue | Covers | Depends on |
|-------|--------|------------|
| [#13] Write the README | TECH-5 | [#18] |
| [#14] Create the judges' test account and sample data | Submission | [#18] |
| [#15] Do a final check on the live URL and submit | Submission | [#13], [#14] and every extra we keep |

## Submission checklist

A submission without a live URL is not judged.

- [ ] Live URL opens in a private browser window
- [ ] Repository link works, and judges have access if it is private
- [ ] README covers what we built, stack and hosting, local setup and known issues
- [ ] Test account has an email, a password, at least one list, and both done and open items
- [ ] Optional: demo video of 3 minutes or less

## Open questions

- [ ] Where will we host the Svelte frontend, FastAPI backend and PostgreSQL database?
- [x] For AUTH-6, do we build password reset or social sign-in first? Both: Google sign-in first, then password reset.

[#1]: https://github.com/smurftyy/warmup/issues/1
[#2]: https://github.com/smurftyy/warmup/issues/2
[#3]: https://github.com/smurftyy/warmup/issues/3
[#4]: https://github.com/smurftyy/warmup/issues/4
[#5]: https://github.com/smurftyy/warmup/issues/5
[#6]: https://github.com/smurftyy/warmup/issues/6
[#7]: https://github.com/smurftyy/warmup/issues/7
[#8]: https://github.com/smurftyy/warmup/issues/8
[#9]: https://github.com/smurftyy/warmup/issues/9
[#10]: https://github.com/smurftyy/warmup/issues/10
[#11]: https://github.com/smurftyy/warmup/issues/11
[#12]: https://github.com/smurftyy/warmup/issues/12
[#13]: https://github.com/smurftyy/warmup/issues/13
[#14]: https://github.com/smurftyy/warmup/issues/14
[#15]: https://github.com/smurftyy/warmup/issues/15
[#17]: https://github.com/smurftyy/warmup/issues/17
[#18]: https://github.com/smurftyy/warmup/issues/18
[#19]: https://github.com/smurftyy/warmup/issues/19
[#20]: https://github.com/smurftyy/warmup/issues/20
[#21]: https://github.com/smurftyy/warmup/issues/21
[#22]: https://github.com/smurftyy/warmup/issues/22
[#23]: https://github.com/smurftyy/warmup/issues/23
[#24]: https://github.com/smurftyy/warmup/issues/24
[#25]: https://github.com/smurftyy/warmup/issues/25
[#26]: https://github.com/smurftyy/warmup/issues/26
