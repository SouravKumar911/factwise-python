
# Factwise Team Project Planner

## Overview
This project implements a team project planner using Python and Django. It provides APIs for managing users, teams, project boards, and tasks.

The application accepts JSON input and returns JSON responses. Application data is persisted locally using files stored in the `db/` directory.

## Features

### User Management
- Create users
- List users
- Describe user details
- Update user display names
- Retrieve the teams a user belongs to

### Team Management
- Create and list teams
- Describe and update team details
- Add users to teams
- Remove users from teams
- List team members

### Board and Task Management
- Create project boards
- List open boards for a team
- Add tasks to boards
- Update task statuses
- Close boards when all tasks are complete
- Export board details to a text file

## Technology Stack
- Python
- Django
- JSON-based local file storage

## Project Structure

- `user.py` — user management implementation
- `team.py` — team management implementation
- `project_board.py` — board and task management
- `storage.py` — local file storage utilities
- `config/` — Django project configuration
- `api/` — Django API views and URL routing
- `db/` — application data files
- `out/` — exported board reports
- `test_user.py` — user API tests
- `test_team.py` — team API tests
- `test_board.py` — board and task tests

## Setup and Execution

1. Install Python 3.11 or a compatible version.
2. Create and activate a virtual environment.
3. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Apply Django migrations:

   ```bash
   python manage.py migrate
   ```

5. Start the development server:

   ```bash
   python manage.py runserver
   ```

6. Access the local API at `http://127.0.0.1:8000/api/`.

## Testing

Run the following commands from the project root:

```bash
python test_user.py
python test_team.py
python test_board.py
python manage.py check
```

## Design Choices and Assumptions

- JSON files are used for local persistence to keep the application simple and easy to inspect during development.
- UUIDs are used as identifiers to reduce the risk of ID collisions.
- Usernames and team names follow the uniqueness rules implemented by the application.
- A team administrator is included in the team's membership.
- A board can be closed only when all its tasks are complete.
- Exported board reports are written to the `out/` directory.
- Django provides the HTTP API layer, while the Python classes implement the business logic.

## Limitations

This project is intended as a local assignment implementation and uses file-based storage. It is not designed for concurrent production workloads without additional locking and deployment hardening.
