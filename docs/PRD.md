# Product Requirements Document: To-Do List Web App

| Field | Value |
| --- | --- |
| Project | ATF AI Challenge, Stage 4: Team warmup |
| Owner | Project manager (@smurftyy) |
| Status | Draft, to be completed |
| Last updated | _YYYY-MM-DD_ |
| Team deadline | 2 January 2027, 10:24 UTC |
| Source brief | [Warm-up exercise brief: To-Do List Web App](https://docs.google.com/document/d/1K1d0M4CAGJPE7cC6kz0zIwJjwKbTID6myBD7BNDvBkI/edit) |

> This document is filled in by the team. Once it is complete, the GitHub issues are updated to match it, and an issue labelled `stretch goal` is opened for each stretch goal marked **Selected** in section 6.

## 1. Overview

_One paragraph: what the product is, who it is for and what "done" means for this warm-up._

## 2. Goals and success criteria

| Goal | How it is measured |
| --- | --- |
| Every required feature works on the live URL | Final verification checklist (issue #15) passes |
| _Add team goals_ | |

### Non-goals

- _Features or work explicitly out of scope._

## 3. Users and core flow

- **Primary user:** _description._
- **Core flow:** sign up → create a list → add items → tick an item off → log out and back in on another device.

## 4. Team and roles

| Member | GitHub handle | Role (backend, frontend, devops, qa, documentation) |
| --- | --- | --- |
| | | Project manager |
| | | |

## 5. Functional requirements

All requirements below are mandatory and come from the brief. Record the implementing issue for each.

| ID | Requirement | Issue |
| --- | --- | --- |
| AUTH-1 | Sign up with an email (or username) and password | #3, #4 |
| AUTH-2 | Log in and log out | #3, #4 |
| AUTH-3 | Session persists across refreshes until logout or expiry | #3, #5 |
| AUTH-4 | Signed-out visitors cannot reach list data and are sent to login | #5 |
| AUTH-5 | Clear errors for wrong credentials, duplicate accounts and empty fields | #3, #4 |
| LIST-1 | Create a list with a name | #6, #7 |
| LIST-2 | Rename a list | #6, #7 |
| LIST-3 | Delete a list, with confirmation | #6, #7 |
| LIST-4 | User sees all of their own lists, and only their own | #6, #7, #10 |
| ITEM-1 | Add an item to a list | #8, #9 |
| ITEM-2 | Edit an item's text | #8, #9 |
| ITEM-3 | Mark an item done and not done | #8, #9 |
| ITEM-4 | Done items are visibly different from open items | #9 |
| ITEM-5 | Delete an item | #8, #9 |
| ITEM-6 | Each list shows its number of open items | #6, #7, #9 |
| DATA-1 | Lists and items are stored on the server | #1, #6, #8 |
| DATA-2 | Same data from any browser or device | #11 |
| DATA-3 | No user can read or change another user's data | #10 |

_Add any team-specific clarifications (for example, email versus username, session length, how done items are styled)._

## 6. Stretch goals

Stretch goals start only after every requirement in section 5 works on the live URL. Mark each one **Selected** or **Not selected**.

| Stretch goal | Decision | Owner | Rationale |
| --- | --- | --- | --- |
| Due dates on items, with overdue items highlighted | _Selected / Not selected_ | | |
| Reorder items by drag and drop | | | |
| Filter by All, Open and Done; "clear completed" button | | | |
| Password reset by email, or sign-in with Google or GitHub | | | |
| Share a list with another user | | | |
| Automated tests on every push (CI) | | | |
| Accessibility: full keyboard use and screen-reader labels | | | |
| Dark mode | | | |

## 7. Technical design

### 7.1 Stack

| Layer | Choice | Reason |
| --- | --- | --- |
| Frontend | | |
| Backend | | |
| Database | | |
| Authentication | _Own implementation or managed service (Clerk, Auth0, Supabase, Firebase Auth)_ | |
| Hosting | | |

### 7.2 Architecture

_Short description or diagram of how the client, API, database and auth fit together._

### 7.3 Data model

| Entity | Fields | Relationships |
| --- | --- | --- |
| User | | |
| List | | Belongs to a user |
| Item | | Belongs to a list |

### 7.4 API contract

| Method | Path | Purpose | Auth required |
| --- | --- | --- | --- |
| | | | |

## 8. Non-functional requirements

- **Security:** passwords hashed; secrets kept out of the repository; HTTPS only; per-user data isolation.
- **Responsive:** usable on phone and desktop.
- **Usability:** a first-time user can sign up, create a list and tick off an item without instructions.
- **Reproducible:** the README's local setup steps work on a clean clone.
- **Availability:** the app stays up through the judging period.

## 9. Milestones

| Date | Milestone | Issues |
| --- | --- | --- |
| | Scaffolding merged into `dev` | #1, #2 |
| | Authentication complete | #3, #4, #5 |
| | Lists and items complete | #6 to #10 |
| | Deployed from `master` | #11 |
| | Polish, README and test account | #12, #13, #14 |
| | Final verification and submission | #15 |

## 10. Risks and open questions

| Item | Owner | Resolution |
| --- | --- | --- |
| | | |

## 11. Sign-off

| Name | Role | Date |
| --- | --- | --- |
| | Project manager | |
