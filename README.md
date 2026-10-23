# Team Project Planner API

## 1. Project Overview

The Team Project Planner is a Django-based backend application for managing users, teams, project boards, and tasks. It provides JSON-based APIs and stores application data in local files.

## 2. Technology Stack

- **Language:** Python
- **Framework:** Django
- **Data storage:** JSON files
- **API format:** JSON
- **Testing:** Python test scripts and HTTP requests

## 3. Features

### User Management
- Create, list, describe, and update users.
- Enforce unique usernames.
- Retrieve teams associated with a user.

### Team Management
- Create, list, describe, and update teams.
- Add and remove team members.
- List team members.
- Enforce the maximum team size of 50 users.

### Project Boards and Tasks
- Create boards for teams.
- List open boards.
- Create tasks and assign them to team members.
- Update task statuses to `OPEN`, `IN_PROGRESS`, or `COMPLETE`.
- Close a board only when all tasks are complete.
- Export board details and tasks to a text report.

## 4. Project Structure

```text
factwise-python/
├── config/                 # Django configuration and URL routing
├── planner/                # Application logic and API views
│   ├── storage.py          # JSON file persistence
│   ├── users.py            # User management
│   ├── teams.py            # Team management
│   ├── boards.py           # Boards and tasks
│   └── views.py             # Django API views
├── db/                     # Local application data
├── out/                    # Exported board reports
├── user_base.py            # User API interface
├── team_base.py            # Team API interface
├── project_board_base.py   # Board API interface
├── manage.py
├── requirements.txt
└── README.md
```

## 5. Installation and Setup

Python must be installed on your system.

### Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### Run Django checks

```powershell
python manage.py check
```

### Start the development server

```powershell
python manage.py runserver
```

The server runs at `http://127.0.0.1:8000/`.

## 6. API Endpoints

All POST endpoints accept JSON request bodies.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/users/` | List users |
| POST | `/api/users/create/` | Create a user |
| POST | `/api/users/describe/` | Retrieve user details |
| POST | `/api/users/update/` | Update a user's display name |
| POST | `/api/users/teams/` | Retrieve a user's teams |
| GET | `/api/teams/` | List teams |
| POST | `/api/teams/create/` | Create a team |
| POST | `/api/teams/describe/` | Retrieve team details |
| POST | `/api/teams/update/` | Update a team |
| POST | `/api/teams/add-users/` | Add team members |
| POST | `/api/teams/remove-users/` | Remove team members |
| POST | `/api/teams/users/` | List team members |
| POST | `/api/boards/create/` | Create a board |
| POST | `/api/boards/list/` | List open boards for a team |
| POST | `/api/boards/close/` | Close a completed board |
| POST | `/api/boards/export/` | Export a board report |
| POST | `/api/tasks/create/` | Create a task |
| POST | `/api/tasks/status/` | Update a task status |

## 7. Storage Design and Implementation Choices

Application data is persisted in JSON files within the `db/` directory. This approach keeps the implementation simple and meets the requirement for local file-based persistence without requiring an external database server.

Users, teams, and boards are stored separately. Unique identifiers connect related records. Board tasks are stored within their respective board records.

Exported text reports are written to the `out/` directory.

The implementation uses UUIDs for identifiers and UTC timestamps for creation and completion times. Validation is performed before data is saved.

## 8. Assumptions

- Team administrators are included in the team's member list when a team is created.
- Duplicate usernames and team names are rejected.
- Task assignments must reference a valid member of the board's team.
- Task creation accepts a `board_id`. If omitted, the implementation infers the board only when exactly one open board exists.
- Since user creation does not define a description field, `display_name` is used as the description returned by `describe_user`.
- The provided base interfaces determine the expected API methods and response formats.

## 9. Testing

The implementation has been manually tested for user creation and updates, team creation and member listing, board creation and listing, task creation, task status updates, board export, and board closure.

Django system checks and HTTP requests have also been used to verify the API integration.

Further automated tests should cover invalid inputs, duplicate records, missing identifiers, team size limits, and attempts to close boards with incomplete tasks.

## 10. Submission

The submission archive should include source code, the base interface files, `requirements.txt`, `README.md`, and relevant tests.

Exclude generated application data from `db/`, generated database files, virtual environments, `__pycache__/`, and imported libraries. Keep the required `db/` and `out/` directories available in the project structure.
