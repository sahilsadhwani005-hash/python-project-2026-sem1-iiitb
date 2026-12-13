# EMS Server (IIITB Club Event Management) - Backend

Made by Team TBD.

## 1. Description

EMS (Event Management System) Server is the backend of an event management system for the clubs of IIIT Bangalore. It is built with **FastAPI** and stores its data in plain JSON files (no database).

For every club it keeps:

- the **club name**
- its **members** (each member has a name and is marked as a core member or not)
- its **events** (title, description, venue, date, guests, participants, volunteers)

The server lets club core members add, edit and delete their club's events, lets students and visitors browse events and clubs, lets a club manage its members and event volunteers, and gives analytics about how many events core members, members and students took part in.

Data is stored in two files that sit next to `main.py`:

- `data.json` - all clubs with their members and events
- `pass.json` - the password of each club (used to allow changes to that club's data)

Reading data (all `GET` endpoints) needs no password. Changing data needs the club's password, and for events also a role (`club core` or `club member`).

Two helper endpoints are also available: `GET /` shows a welcome message with a pointer to the manual (`/docs`), and `GET /health` reports that the server is online.

---

## 2. Running the program (from Git)

You need **Git** and **Python 3.10 or newer** installed.

The backend lives in the `server` folder of the `SpandanJ-Branch` branch:
<https://github.com/spandanCoder2/python-project-2026-sem1-iiitb/blob/SpandanJ-Branch/server/main.py>

### Windows (Command Prompt or PowerShell)

```bash
git clone https://github.com/spandanCoder2/python-project-2026-sem1-iiitb.git
cd python-project-2026-sem1-iiitb
git checkout SpandanJ-Branch
cd server

python -m venv venv
venv\Scripts\activate

pip install fastapi uvicorn
uvicorn main:app --reload
```

### Linux

```bash
git clone https://github.com/spandanCoder2/python-project-2026-sem1-iiitb.git
cd python-project-2026-sem1-iiitb
git checkout SpandanJ-Branch
cd server

python3 -m venv venv
source venv/bin/activate

pip install fastapi uvicorn
uvicorn main:app --reload
```

When the server starts, open <http://127.0.0.1:8000/docs> in a browser to try every endpoint.

Note: `data.json` and `pass.json` must be present in the same folder as `main.py` (the `server` folder) before you start the server.

---

## 3. Query and Path Parameters

Every endpoint, with the parameters it takes and what it does.

**Body formats used below**

- **Event body** (JSON): `title`, `description`, `venue`, `date` (`DD-MM-YYYY`), `members`, `guests`, `participants`, `volunteers` (lists of names), `need_volunteers` (true/false)
- **Member body** (JSON): `name`, `isCore` (true/false)

| Endpoint | Parameters | What it does |
|---|---|---|
| `GET /` | none | Returns a welcome message and the address of the manual (`/docs`). |
| `GET /health` | none | Returns `{"status": "ONLINE!"}` to show the server is running. |
| `GET /events` | **Query:** `club_name` (optional), `event_name` (optional), `date_after` (optional, `DD-MM-YYYY`, default `01-01-0001`) | Lists events of all clubs, sorted by date. `club_name` and `event_name` match part of the name. `date_after` keeps only events on or after that date. |
| `POST /events` | **Query:** `club`, `role` (must be `club core`), `password` <br> **Body:** Event body (`title` and a valid `date` are required) | Adds a new event to the club. |
| `PATCH /events` | **Query:** `club`, `event` (title of the event to change), `role` (`club core` or `club member`), `password` <br> **Body:** Event body (only the fields to change) | Changes the given fields of an existing event. |
| `DELETE /events` | **Query:** `club`, `title`, `role` (must be `club core`), `password` | Deletes the event with that title from the club. |
| `GET /analytics/core` | **Query:** `club_name` (optional), `core_name` (optional) | Returns each core member and the number of events they organised (were listed in the event's `members`). |
| `GET /analytics/member` | **Query:** `club_name` (optional), `member` (optional) | Returns each non-core member and the number of events they volunteered in. |
| `GET /analytics/students` | **Query:** `club_name` (optional), `student` (optional) | Returns each student and the number of events they took part in as a participant. |
| `GET /club` | **Query:** `club_name` (optional), `event_name` (optional), `member_name` (optional) | Returns the clubs (with their members and events) that match the filters. With no filters it returns all clubs. |
| `POST /club` | **Query:** `club_name`, `password` | Creates a new club and saves its password. The password must be strong (see Rules). |
| `PATCH /club` | **Query:** `initial_club_name`, `new_club_name`, `initial_password`, `new_password` | Renames a club and sets a new password for it. |
| `DELETE /club` | **Query:** `club_name`, `password` | Deletes the club and its saved password. |
| `POST /{club_name}/{event_name}/volunteer` | **Path:** `club_name`, `event_name` <br> **Query:** `volunteer` (name), `event` (event title), `password` | Adds a volunteer to the event given in `event`. The `event_name` in the path is not read by the code. |
| `GET /{club_name}/{event_name}/volunteers` | **Path:** `club_name`, `event_name` | Returns the list of volunteers of that event. |
| `POST /{club_name}/club_member` | **Path:** `club_name` <br> **Query:** `password` <br> **Body:** Member body (`name` is needed) | Adds a member to the club. |
| `PATCH /{club_name}/club_member` | **Path:** `club_name` <br> **Query:** `password` <br> **Body:** a list of Member bodies (`name` is needed in each) | Updates each listed member of the club. A member is found by `name`. |
| `DELETE /{club_name}/club_member` | **Path:** `club_name` <br> **Query:** `club_member` (name), `password` | Removes the member from the club. |

---

## 4. Rules

**Who can do what**

- All `GET` endpoints are open to everyone and need no password.
- Every change to a club's data needs that club's **password** (as the `password` query parameter). A wrong or missing password is refused with 403.
- Adding and deleting events needs the role **`club core`**. Editing an event is allowed for **`club core`** and **`club member`**. The role is sent in the `role` query parameter.
- A new club can be created without a password check, but the password it is created with must be strong.

**Data rules**

- Dates must be written as **`DD-MM-YYYY`** and must be a real calendar date (`31-02-2026` is refused, leap years are handled). This is checked when adding or editing an event and for `date_after` in `GET /events`.
- A new event must have a **title** and a **valid date**.
- Two events in the same club cannot have the same title when adding an event (capital letters are ignored).
- Two clubs cannot have the same name (capital letters and extra spaces are ignored). Club names are saved in lowercase.
- A club password must have **at least 8 characters, an uppercase letter, a lowercase letter, a digit and a special character**. The same applies to the new password in `PATCH /club`.
- A volunteer already on an event's list is refused. This check compares in lowercase, so it catches names that were stored in lowercase.
- Names of clubs, events and members are matched ignoring capital letters and extra spaces. Filters in the `GET` endpoints match part of a name, except `event_name` and `member_name` in `GET /club`, which must match the full name.
- `GET /events` returns events sorted by date, earliest first. Events with a missing or invalid date come last.
- Deleting a club also deletes its password, and renaming a club updates its name in both files.

---

## 5. Status Codes

| Code | Where it appears | What it does in this file | What it prevents |
|---|---|---|---|
| **200** | `GET /`, `GET /health`, `GET /events`, `GET /club`, `GET /{club}/{event}/volunteers`, the 3 `/analytics/*` endpoints, `PATCH /events`, `PATCH /club`, `PATCH /{club}/club_member` | The read or change worked. The PATCH endpoints reply with `null`. | Nothing. It only confirms success. |
| **201** | `POST /events`, `POST /club`, `POST /{club}/{event}/volunteer`, `POST /{club}/club_member` | A new event, club, volunteer or member was added, and the reply body is `null`. `POST /club` also writes the club's password into `pass.json`. | Nothing. It tells the caller something new was created. |
| **204** | `DELETE /events`, `DELETE /club`, `DELETE /{club}/club_member` | The delete worked and there is no reply body. `DELETE /club` also removes the club's entry from `pass.json`. | Nothing. It only confirms success. |
| **400** | `GET /events`, `PATCH /events`, `POST /club`, `PATCH /club` | `GET /events` rejects a `date_after` that is not a real `DD-MM-YYYY` date. `PATCH /events` rejects an invalid date. `POST /club` and `PATCH /club` reject a password that isn't strong. | Dates like `31-02-2026` or `5-11-2026` being used or saved, and weak club passwords (under 8 characters, or missing an uppercase letter, lowercase letter, digit or symbol). |
| **403** | `POST`, `DELETE` and `PATCH /events`, `DELETE /club`, `PATCH /club`, `POST /{club}/{event}/volunteer`, and the member `POST`, `PATCH` and `DELETE` | The password is wrong or missing. On the event endpoints it also fires for a role that isn't allowed: `POST` and `DELETE` need `club core`, and `PATCH` accepts `club core` or `club member`. | Strangers or students changing a club's data. On the event endpoints, `DELETE /club`, `PATCH /club` and `PATCH /{club}/club_member`, an unknown club also gives 403, not 404, because the password is checked first. |
| **404** | `GET /club`, `POST /events`, `DELETE` and `PATCH /events`, `PATCH /club`, both volunteer endpoints, and the member `POST`, `PATCH` and `DELETE` | The club, event or member can't be found. `GET /club` returns 404 when its filters match nothing. `DELETE /events` also returns 404 when no `title` is sent. `POST /events` returns 404 when the title is missing or the date is invalid. | Acting on something that doesn't exist, like deleting a missing event or adding a volunteer to an unknown event. |
| **409** | `POST /events`, `POST /club`, `POST /{club}/{event}/volunteer`, `POST /{club}/club_member` | `POST /events` refuses an event whose title already exists in that club, ignoring letter case. `POST /club` refuses a club name that already exists. The volunteer endpoint refuses a name already on the event's list, but only when that name is in lowercase. `POST /{club}/club_member` has a "member already exists" check that never triggers. | Duplicate events in one club, two clubs with the same name (which would also clash in `pass.json`), and repeated volunteers (only for lowercase names). |
| **422** | Added automatically by FastAPI, not written in the code | A required query parameter is missing (for example `role`, `club`, `event` or `club_member`, and `password` where it is required), a body value has the wrong type (for example `isCore: "maybe"`), or the body of `PATCH /{club}/club_member` is not a list. | Malformed requests reaching the endpoint functions. Because `role` is a required parameter, a missing role gives 422, not 401. |
| **500** | Not raised on purpose | An unhandled crash. It happens on `POST /{club}/club_member` or `PATCH /{club}/club_member` when a member has no `name`, and on `POST /{club}/{event}/volunteer` for an event that has no `volunteers` list (for example an event added without one). | Nothing. These are bugs. |

There is no 401 anywhere in the file.

---

## 6. Contributions

**Spandan P**

- `POST /events` - Post Event
- `PATCH /events` - Patch Event
- `DELETE /events` - Delete Event

**Spandan J**

- `GET /events` - Get Events
- `GET /club` - Get Club
- Frontend

**Agustya**

- `GET /analytics/core`
- `GET /analytics/member`
- `GET /analytics/students`

**Sahil**

- `PATCH /club` - Patch Club
- `POST /{club_name}/club_member`
- `PATCH /{club_name}/club_member`
- `DELETE /{club_name}/club_member`

**Priyanshu**

- `POST /club` - Post Club
- `DELETE /club` - Delete Club

**Yashraj**

- `POST /{club_name}/{event_name}/volunteer`
- `GET /{club_name}/{event_name}/volunteers`
