# EMS Server (IIITB Club Event Management)

Made by Team TBD.

## 1. Description

EMS (Event Management System) Server is the backend of an event management system for the clubs of IIIT Bangalore. It is built with **FastAPI** and stores its data in JSON files.


For every club it keeps:

- the **club name**
- its **members** (each member has a name and is marked as a core member or not)
- its **events** (title, description, venue, date, guests, participants, volunteers)

The EMS lets club core members add, edit and delete their club's events, lets students and visitors browse events and clubs, lets a club member manage its members and event volunteers, and gives analytics about how many events core members, members and students took part in.

Data is stored in two files that sit next to `main.py`:

- `data.json` - all clubs with their members and events
- `pass.json` - the password of each club (used to allow changes to that club's data)

Reading data (all `GET` endpoints) needs no password.
Changing data needs the club's password
And also the field of role (`club core` or `club member`).

---

## 2. Running the program (from Git)

You need **Python 3.10 or newer** installed.

### Windows (Command Prompt or PowerShell)

```bash
cd python-project-2026-sem1-iiitb
cd server
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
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

## 3. Rules

**Permission Rules**

**Data Rules**
Rule 1:
- A club password must have **at least 8 characters, an uppercase letter, a lowercase letter, a digit and a special character**. The same applies to the new password in `PATCH /club`.

Rule 2: 
- Dates must be written as **`DD-MM-YYYY`** and must be a real calendar date (`31-02-2026` is refused). This is checked when adding or editing an event and for `date_after` in `GET /events`.

Rule 3 (Causes Error code 409):
- Two events in the same club cannot have the same title when adding an event (case-insensitive).
- Two clubs cannot have the same name (case-insensitive and whitespaces are ignored). 
- Two volunteers/(club) members/participants cannot have the exact same name (first and last names) for one single event/club. (This is checked in string.strip().lower())

Misc. Rules
- A new event must have a **title** (title can be empty) and a **valid date**.
- Club names are saved in lowercase.
- Names of clubs, events and members are matched case-insensitively and white spaces. Filters in the `GET` endpoints match part of a name, except `event_name` and `member_name` in `GET /club`, which must match the full name.
- `GET /events` returns events sorted by date, earliest first. Events with a missing or invalid date come last.
- Deleting a club also deletes its password, and renaming a club updates its name in both files.

- All `GET` endpoints are open to everyone and need no password.
- Adding and deleting an event, adding, deleting and editing a club or a club member needs the role to be **`club core`** and a **password**, a wrong/missing password returns a error 403 (Access Denied). 
- Editing an event requires the role to be either **`club core`** or **`club member`**. 
- A new club can be created with a password check, and the password it is created with must be strong (Refer to Data Rules).

---

## 4. Query and Path Parameters

Every endpoint, with the parameters it takes and what it does.

**Body formats used below**

- **Event body** (JSON): `title`, `description`, `venue`, `date` (`DD-MM-YYYY`), `members`, `guests`, `participants`, `volunteers` (lists of names), `need_volunteers` (true/false)
- **Member body** (JSON): `name`, `isCore` (true/false)

| Endpoint | Parameters | What it does |
|---|---|---|
| `GET /` | none | Returns a welcome message and the address of the manual (`/docs`). |
| `GET /health` | none | Returns `{"status": "ONLINE!"}` to show the server is running. |
| `GET /events` | **Query:** `club_name` (optional), `event_name` (optional), `date_after` (required (validated manually, not by FastAPI)), `DD-MM-YYYY`, default (`01-01-0001`) | Lists events of all clubs, sorted by date. `club_name` and `event_name` match part of the name. `date_after` keeps only events on or after that date. |
| `POST /events` | **Query:** `club`, `role` (must be `club core`), `password` <br> **Body:** Event body (`title` and a valid `date` are required) | Adds a new event to the club. |
| `PATCH /events` | **Query:** `club`, `event` (title of the event to change), `role` (`club core` or `club member`), `password` <br> **Body:** Event body (only the fields to change) | Changes the given fields of an existing event. |
| `DELETE /events` | **Query:** `club`, `title`, `role` (must be `club core`), `password` | Deletes the event with that title from the club. |
| `GET /analytics/core` | **Query:** `club_name` (optional), `core_name` (optional) | Returns each core member and the number of events they organised (were listed in the event's `members`). |
| `GET /analytics/member` | **Query:** `club_name` (optional), `member` (optional) | Returns each non-core member and the number of events they volunteered in. |
| `GET /analytics/students` | **Query:** `club_name` (optional), `student` (optional) | Returns each student and the number of events they took part in as a participant. |
| `GET /club` | **Query:** `club_name` (optional), `event_name` (optional), `member_name` (optional) | Returns the clubs (with their members and events) that match the filters. With no filters it returns all clubs. |
| `POST /club` | **Query:** `club_name`, `password` | Creates a new club and saves its password. The password must be strong (see Data Rules). |
| `PATCH /club` | **Query:** `initial_club_name`, `new_club_name`, `initial_password`, `new_password` | Renames a club and sets a new password for it. The password must be strong (see Data Rules) |
| `DELETE /club` | **Query:** `club_name`, `password` (password must be of the club that is to be deleted) | Deletes the club and its saved password. |
| `POST /{club_name}/{event_name}/volunteer` | **Path:** `club_name`, `event_name` <br> **Query:** `volunteer` (name), `event` (event title), `password` | Adds a volunteer to the event given in `event`. |
| `GET /{club_name}/{event_name}/volunteers` | **Path:** `club_name`, `event_name` | Returns the list of volunteers of that event. |
| `POST /{club_name}/club_member` | **Path:** `club_name` <br> **Query:** `password` <br> **Body:** Member body (`name` is needed) | Adds a member to the club. |
| `PATCH /{club_name}/club_member` | **Path:** `club_name` <br> **Query:** `password` <br> **Body:** a list of Member bodies (`name` is needed) | Updates the member of the club. A member is found by `name`. |
| `DELETE /{club_name}/club_member` | **Path:** `club_name` <br> **Query:** `club_member` (name), `password` | Removes the member from the club. |

---

## 5. Status Codes

Every row is one tested request against the unmodified `main.py`, `data.json` and `pass.json`: the endpoint, the test input, the status code the server actually returned, and why the code behaves that way.

| Endpoint | HTTP Method & Path | Test Case / Input | Actual Status Code | Observed Code Behavior |
|---|---|---|---|---|
| Home Page | `GET /` | Successful home page request | **200** | Returns welcome message JSON dict. |
| Health Check | `GET /health` | Successful health check request | **200** | Returns {'status': 'ONLINE!'}. |
| GET Events | `GET /events` | Successful get request (no filters) | **200** | Uses default date_after='01-01-0001'; returns all events sorted by date. |
| GET Events | `GET /events` | Successful get request (valid club_name, event_name, date_after) | **200** | Filters events by club, title substring, and date_after; returns sorted list. |
| GET Events | `GET /events` | Date is invalid (wrong format e.g. '2026-11-05' or invalid calendar date e.g. '31-02-2026') | **400** | date_valid() returns False -> raises HTTPException(400, "Invalid Date (must be of the format 'DD-MM-YYYY')"). |
| GET Events | `GET /events` | Club or event does not exist | **200** | No 404 check in code; returns empty list []. |
| POST Event | `POST /events` | Posted successfully (role='club core', valid club & password, title & valid date) | **201** | Appends event to data.json and returns 201 Created. |
| POST Event | `POST /events` | Event already exists (case-insensitive, any position in club events) | **409** | searchInList() checks all items case-insensitively -> raises HTTPException(409, 'Event already exist'). |
| POST Event | `POST /events` | Title is omitted (None) in JSON body | **404** | event_details.get('title') is None -> raises HTTPException(404, 'No event title provided, or date is invalid'). |
| POST Event | `POST /events` | Title is empty string '' with valid date | **201** | Empty string != None, so accepted and saved with 201. |
| POST Event | `POST /events` | Date is invalid string (e.g. '31-02-2026' or '2026-12-15') | **404** | date_valid() returns False -> falls into else branch raising HTTPException(404, 'No event title provided, or date is invalid'). |
| POST Event | `POST /events` | Date is omitted (None) in JSON body (with non-None title) | **404** | date_valid(None) returns False (it first checks that the value is a string) -> falls into else branch raising HTTPException(404, 'No event title provided, or date is invalid'). |
| POST Event | `POST /events` | Password is wrong | **403** | check_password() returns False -> HTTPException(403, 'Access Denied.'). |
| POST Event | `POST /events` | Role is not 'club core' (e.g. 'club member' or 'student') | **403** | Exact role check fails -> HTTPException(403, 'Access Denied.'). |
| POST Event | `POST /events` | Club not in pass.json / unknown club | **403** | check_password() fails first -> 403. (404 'Club not found' is only reachable if club is in pass.json with matching password but missing from data.json.) |
| POST Event | `POST /events` | Missing required query params (role or club) | **422** | FastAPI validation fails for missing required query parameter(s). |
| DELETE Event | `DELETE /events` | Successful (valid club, role='club core', title, password) | **204** | Removes event from data.json and returns 204 No Content. |
| DELETE Event | `DELETE /events` | Event not found (valid club, role, password) | **404** | find_position_of_event() returns -1 -> HTTPException(404, 'Club or Event not found.'). |
| DELETE Event | `DELETE /events` | Title omitted (defaults to None) | **404** | find_position_of_event() handles None safely and returns -1 -> HTTPException(404). |
| DELETE Event | `DELETE /events` | Password invalid or club not in pass.json | **403** | check_password() returns False -> HTTPException(403, 'Access Denied.'). |
| DELETE Event | `DELETE /events` | Role is not 'club core' | **403** | Exact role check fails -> HTTPException(403, 'Access Denied.'). |
| DELETE Event | `DELETE /events` | Missing required query params (club or role) | **422** | FastAPI validation fails for missing required query parameter(s). |
| PATCH Event | `PATCH /events` | Successful (role='club core' or 'club member', partial/full update, valid or omitted date) | **200** | Updates provided fields on the matching event, writes data.json, returns 200. |
| PATCH Event | `PATCH /events` | Date in body is invalid (e.g. '31-02-2026') | **400** | date_valid() returns False -> raises HTTPException(400, 'Invalid date'). |
| PATCH Event | `PATCH /events` | Event not found (valid club, password, role) | **404** | find_position_of_event() returns -1 -> HTTPException(404, 'Club or Event not found.'). |
| PATCH Event | `PATCH /events` | Club not found (not in pass.json) | **403** | check_password() runs first and fails -> HTTPException(403, 'Access Denied.'). |
| PATCH Event | `PATCH /events` | Password invalid | **403** | check_password() returns False -> HTTPException(403, 'Access Denied.'). |
| PATCH Event | `PATCH /events` | Role invalid (neither 'club core' nor 'club member') | **403** | Role check fails -> HTTPException(403, 'Access Denied.'). |
| PATCH Event | `PATCH /events` | Missing required query params (event, club, or role) | **422** | FastAPI validation fails for missing required query parameter(s). |
| Core Analytics | `GET /analytics/core` | Successful (valid club_name / core_name or no filters) | **200** | Returns dict of core member event counts. |
| Core Analytics | `GET /analytics/core` | Club does not exist | **200** | No 404 check in code; returns empty dict {}. |
| Member Analytics | `GET /analytics/member` | Successful (valid club_name / member or no filters) | **200** | Returns dict of non-core member volunteer counts. |
| Member Analytics | `GET /analytics/member` | Club does not exist | **200** | No 404 check in code; returns empty dict {}. |
| Student Analytics | `GET /analytics/students` | Successful (valid club_name / student or no filters) | **200** | Returns dict of student participation counts. |
| Student Analytics | `GET /analytics/students` | Club does not exist | **200** | No 404 check in code; returns empty dict {}. |
| GET Club | `GET /club` | Successful (no filters or valid club_name / event_name / member_name) | **200** | Returns matching club objects (all three filters now work properly). |
| GET Club | `GET /club` | Club / Event / Member does not exist | **404** | results == [] -> raises HTTPException(404, 'Club/Event/Member not found'). |
| POST Club | `POST /club` | Successful (new club_name & strong password) | **201** | Appends club to data.json and pass.json, returns 201 Created. |
| POST Club | `POST /club` | Club already exists (case-insensitive) | **409** | find_position() != -1 -> raises HTTPException(409, 'Club already exists'). |
| POST Club | `POST /club` | Password is too weak (fails >=8 chars, upper, lower, digit, special) | **400** | password_strength() returns False -> raises HTTPException(400, 'Password is not strong enough.'). |
| POST Club | `POST /club` | Missing required club_name or password | **422** | FastAPI validation fails for missing required query parameter(s). |
| DELETE Club | `DELETE /club` | Successful (existing club_name & valid password) | **204** | Removes club from both data.json and pass.json, returns 204 No Content. |
| DELETE Club | `DELETE /club` | Password invalid OR club not in pass.json (e.g. 'unknown' or '8bit') | **403** | check_password() runs first and fails -> 403. (404 'Club not found' only reachable if club is in pass.json but absent from data.json.) |
| DELETE Club | `DELETE /club` | Missing required club_name or password | **422** | FastAPI validation fails for missing required query parameter(s). |
| PATCH Club | `PATCH /club` | Successful (existing club, valid initial_password, strong new_password) | **200** | Updates club name & password in data.json and pass.json, returns 200. |
| PATCH Club | `PATCH /club` | Club not found in data.json | **404** | find_position() == -1 -> raises HTTPException(404, 'club not found! '). |
| PATCH Club | `PATCH /club` | Initial password wrong (or club missing from pass.json) | **403** | check_password() / find_pass_position() fails -> raises HTTPException(403, 'Access Denied'). |
| PATCH Club | `PATCH /club` | New password is too weak | **400** | password_strength() returns False -> raises HTTPException(400, 'Password is not strong enough.'). |
| PATCH Club | `PATCH /club` | Missing required query parameters | **422** | FastAPI validation fails for missing required query parameter(s). |
| POST Volunteer | `POST /{club_name}/{event_name}/volunteer` | Successful (valid club, 'event' query param, new volunteer, valid password) | **201** | Appends volunteer to event and saves data.json, returns 201. (Note: path uses {event_name} but function expects query param 'event'.) |
| POST Volunteer | `POST /{club_name}/{event_name}/volunteer` | Volunteer already exists (stored in Title Case, e.g. 'Ananya Rao') | **201** | Compares volunteer.strip().lower() against Title Case list -> not found -> duplicate appended with 201. |
| POST Volunteer | `POST /{club_name}/{event_name}/volunteer` | Volunteer already exists (stored in all-lowercase) | **409** | volunteer.strip().lower() matches lowercase entry -> raises HTTPException(409, 'Volunteer already exists.'). |
| POST Volunteer | `POST /{club_name}/{event_name}/volunteer` | Password invalid (valid club & event) | **403** | check_password() returns False -> raises HTTPException(403, 'Access Denied.'). |
| POST Volunteer | `POST /{club_name}/{event_name}/volunteer` | Club not found | **404** | find_position() == -1 -> raises HTTPException(404, 'Club not found'). (Note: pre-check indexes data[-1]['events'][-1] first.) |
| POST Volunteer | `POST /{club_name}/{event_name}/volunteer` | Event not found (valid club) | **404** | find_position_of_event() == -1 -> raises HTTPException(404, 'Event not found'). |
| POST Volunteer | `POST /{club_name}/{event_name}/volunteer` | Missing required query param ('event', 'volunteer', or 'password') | **422** | FastAPI validation fails (e.g. 'event' is required as query param because path param is named 'event_name'). |
| GET Volunteers | `GET /{club_name}/{event_name}/volunteers` | Successful (valid club_name & event_name) | **200** | Returns list of volunteers for the event. |
| GET Volunteers | `GET /{club_name}/{event_name}/volunteers` | Club not found | **404** | find_position() == -1 -> raises HTTPException(404, 'Volunteers not found.'). |
| GET Volunteers | `GET /{club_name}/{event_name}/volunteers` | Event not found (valid club) | **404** | find_position_of_event() == -1 -> raises HTTPException(404, 'Event not found.'). |
| POST Club Member | `POST /{club_name}/club_member` | Successful (valid club, valid password, new Member body) | **201** | Appends member dict to club's members list, saves data.json, returns 201. |
| POST Club Member | `POST /{club_name}/club_member` | Member already exists (e.g. 'aarav mehta') | **201** | Checks `d['name'] not in members` (str vs list of dicts is always True), so 409 is unreachable and duplicate is appended. |
| POST Club Member | `POST /{club_name}/club_member` | Member body missing 'name' (None) | **500** | exclude_none=True drops 'name', so d['name'] raises KeyError: 'name'. |
| POST Club Member | `POST /{club_name}/club_member` | Password incorrect | **403** | check_password() returns False -> raises HTTPException(403, 'Password is incorrect'). |
| POST Club Member | `POST /{club_name}/club_member` | Club not found | **404** | find_position() == -1 -> raises HTTPException(404, 'Club not found'). |
| POST Club Member | `POST /{club_name}/club_member` | Missing password or invalid Member body type | **422** | FastAPI / Pydantic validation fails. |
| PATCH Club Member | `PATCH /{club_name}/club_member` | Successful (valid club, valid password, list[Member] with existing member) | **200** | Updates each matching member dict in data.json and returns 200. |
| PATCH Club Member | `PATCH /{club_name}/club_member` | Member not found in club | **404** | find_member_position() == -1 -> raises HTTPException(404, 'Club Member not found'). |
| PATCH Club Member | `PATCH /{club_name}/club_member` | Member body item missing 'name' (None) | **500** | exclude_none=True drops 'name', so d['name'] raises KeyError: 'name'. |
| PATCH Club Member | `PATCH /{club_name}/club_member` | Password invalid or club not in pass.json | **403** | check_password() returns False -> raises HTTPException(403, 'Access Denied'). |
| PATCH Club Member | `PATCH /{club_name}/club_member` | Invalid body (single object instead of list[Member]) or missing password | **422** | Pydantic / FastAPI validation fails. |
| DELETE Club Member | `DELETE /{club_name}/club_member` | Successful (valid club, existing club_member, valid password) | **204** | Removes member from club's members list, saves data.json, returns 204 No Content. |
| DELETE Club Member | `DELETE /{club_name}/club_member` | Club not found | **404** | find_member_position() raises HTTPException(404, 'Club not found.'). |
| DELETE Club Member | `DELETE /{club_name}/club_member` | Member not found (valid club) | **404** | find_member_position() returns -1 -> raises HTTPException(404, 'Club member not found'). |
| DELETE Club Member | `DELETE /{club_name}/club_member` | Password invalid (valid club & existing member) | **403** | check_password() returns False -> raises HTTPException(403, 'Access Denied'). |
| DELETE Club Member | `DELETE /{club_name}/club_member` | Missing required query params (club_member or password) | **422** | FastAPI validation fails for missing required query parameter(s). |

### Summary

| Status Code | Meaning | Test Case Count | % of Total |
|---|---|---|---|
| 200 | OK | 16 | 21.3% |
| 201 | Created | 7 | 9.3% |
| 204 | No Content | 3 | 4.0% |
| 400 | Bad Request | 4 | 5.3% |
| 403 | Forbidden | 14 | 18.7% |
| 404 | Not Found | 16 | 21.3% |
| 409 | Conflict | 3 | 4.0% |
| 422 | Unprocessable Entity | 10 | 13.3% |
| 500 | Internal Server Error (Edge-Case Bug) | 2 | 2.7% |
| **Total** | **All Tested Scenarios (18 Endpoints)** | **75** | **100.0%** |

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
