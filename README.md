# Factwise Team Project Planner

## Overview
A comprehensive team project planner tool built with Django that provides RESTful APIs for managing users, teams, and project boards with task management capabilities. The application uses local file storage (JSON) for data persistence.

## Architecture & Design Choices

### Why Django?
- **Built-in HTTP handling**: Django provides robust request/response handling, URL routing, and middleware support out of the box
- **Clean separation**: Clear separation between views (HTTP layer), managers (business logic), and storage (data layer)
- **Scalability**: Easy to transition from file storage to database if needed in the future
- **Production-ready**: Includes security features, error handling, and development server

### Why JSON File Storage?
- **Simplicity**: Meets the requirement for local file storage without database overhead
- **Transparency**: Data is human-readable and easily inspectable
- **Portability**: No database setup required; data files can be backed up easily
- **Thread-safe operations**: Implemented locking for atomic read-modify-write operations

### Design Patterns
- **Repository Pattern**: `FileStorage` class abstracts all data persistence operations
- **Manager Pattern**: Separate manager classes (UserManager, TeamManager, BoardManager) handle business logic
- **Exception Hierarchy**: Custom exceptions (ValidationError, NotFoundError, BusinessRuleError) for clear error handling
- **Validation Layer**: Centralized validation utilities in serializers.py

## Project Structure

```
factwise-python/
├── factwise/                 # Django project configuration
│   ├── settings.py          # Django settings
│   ├── urls.py              # Main URL routing
│   └── wsgi.py              # WSGI configuration
├── planner/                  # Main application
│   ├── storage.py           # File-based persistence layer
│   ├── serializers.py       # JSON parsing & validation utilities
│   ├── user_manager.py      # User management (extends UserBase)
│   ├── team_manager.py      # Team management (extends TeamBase)
│   ├── board_manager.py     # Board & task management (extends ProjectBoardBase)
│   ├── views.py             # Django HTTP views
│   └── urls.py              # API endpoint routing
├── db/                       # Data persistence (JSON files)
│   ├── users.json
│   ├── teams.json
│   ├── boards.json
│   └── tasks.json
├── out/                      # Board export files
├── user_base.py             # Abstract base class for users
├── team_base.py             # Abstract base class for teams
├── project_board_base.py    # Abstract base class for boards
├── manage.py                # Django management script
└── requirements.txt         # Project dependencies
```

## Setup & Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Installation Steps

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run Django migrations** (not needed for file storage, but initializes Django):
   ```bash
   python manage.py migrate
   ```

3. **Start the development server**:
   ```bash
   python manage.py runserver
   ```
   The API will be available at `http://localhost:8000`

## API Documentation

### User Management

#### Create User
- **Endpoint**: `POST /api/users/create/`
- **Body**: `{"name": "username", "display_name": "Display Name"}`
- **Response**: `{"id": "<user_id>"}`
- **Constraints**: 
  - Name must be unique
  - Name and display_name must be non-empty strings
  - Max 64 characters for name and display_name

#### List Users
- **Endpoint**: `GET /api/users/list/`
- **Response**: Array of users with name, display_name, creation_time

#### Describe User
- **Endpoint**: `GET /api/users/<user_id>/`
- **Response**: User details

#### Update User
- **Endpoint**: `PUT /api/users/<user_id>/update/`
- **Body**: `{"user": {"display_name": "New Name"}}`
- **Constraints**: Name cannot be updated; display_name max 128 characters

#### Get User Teams
- **Endpoint**: `GET /api/users/<user_id>/teams/`
- **Response**: Array of teams the user belongs to

### Team Management

#### Create Team
- **Endpoint**: `POST /api/teams/create/`
- **Body**: `{"name": "team_name", "description": "Description", "admin": "<user_id>"}`
- **Response**: `{"id": "<team_id>"}`
- **Constraints**: 
  - Team name must be unique
  - Max 64 chars for name, 128 chars for description
  - Admin user must exist

#### List Teams
- **Endpoint**: `GET /api/teams/list/`
- **Response**: Array of teams

#### Describe Team
- **Endpoint**: `GET /api/teams/<team_id>/`
- **Response**: Team details

#### Update Team
- **Endpoint**: `PUT /api/teams/<team_id>/update/`
- **Body**: `{"team": {"name": "New Name", "description": "...", "admin": "<user_id>"}}`

#### Add Users to Team
- **Endpoint**: `POST /api/teams/<team_id>/users/add/`
- **Body**: `{"users": ["user_id1", "user_id2"]}`
- **Constraints**: Max 50 users per team

#### Remove Users from Team
- **Endpoint**: `DELETE /api/teams/<team_id>/users/remove/`
- **Body**: `{"users": ["user_id1"]}`
- **Constraints**: Cannot remove team admin

#### List Team Users
- **Endpoint**: `GET /api/teams/<team_id>/users/`
- **Response**: Array of team members

### Board & Task Management

#### Create Board
- **Endpoint**: `POST /api/boards/create/`
- **Body**: `{"name": "board_name", "description": "Description", "team_id": "<team_id>"}`
- **Response**: `{"id": "<board_id>"}`
- **Constraints**: Board name must be unique per team

#### List Boards
- **Endpoint**: `GET /api/teams/<team_id>/boards/`
- **Response**: Array of **OPEN** boards for the team

#### Describe Board
- **Endpoint**: `GET /api/boards/<board_id>/`
- **Response**: Board details including status

#### Close Board
- **Endpoint**: `POST /api/boards/<board_id>/close/`
- **Constraints**: All tasks must be COMPLETE

#### Add Task
- **Endpoint**: `POST /api/boards/<board_id>/tasks/`
- **Body**: `{"title": "Task Title", "description": "Description", "user_id": "<user_id>"}`
- **Response**: `{"id": "<task_id>"}`
- **Constraints**: 
  - Can only add to OPEN boards
  - Assignee user must belong to the board's team
  - Task title must be unique per board

#### Update Task Status
- **Endpoint**: `PUT /api/tasks/<task_id>/status/`
- **Body**: `{"status": "OPEN|IN_PROGRESS|COMPLETE"}`

#### Export Board
- **Endpoint**: `GET /api/boards/<board_id>/export/`
- **Response**: `{"out_file": "board_<board_id>.txt"}`
- **Output**: Formatted text file in `out/` directory

## Example Usage

### Using cURL

```bash
# Create a user
curl -X POST http://localhost:8000/api/users/create/ \
  -H "Content-Type: application/json" \
  -d '{"name": "john_doe", "display_name": "John Doe"}'

# Create a team
curl -X POST http://localhost:8000/api/teams/create/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Dev Team", "description": "Development Team", "admin": "<user_id>"}'

# Create a board
curl -X POST http://localhost:8000/api/boards/create/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Sprint 1", "description": "First Sprint", "team_id": "<team_id>"}'

# Add a task
curl -X POST http://localhost:8000/api/boards/<board_id>/tasks/ \
  -H "Content-Type: application/json" \
  -d '{"title": "Implement Login", "description": "User login feature", "user_id": "<user_id>"}'

# Export board
curl http://localhost:8000/api/boards/<board_id>/export/
```

## Assumptions Made

1. **Admin Auto-Membership**: When creating a team, the admin is automatically added as a member
2. **Soft Uniqueness**: User names and team names are globally unique; board names are unique within a team; task titles are unique within a board
3. **ISO 8601 Timestamps**: All datetime fields use ISO 8601 format (e.g., "2024-01-15T10:30:00.123456")
4. **UUID for IDs**: All entity IDs are UUIDs for guaranteed uniqueness
5. **Status Transitions**: Tasks can transition freely between OPEN, IN_PROGRESS, and COMPLETE states
6. **Board Status**: Boards start as OPEN and can only transition to CLOSED (no reopening)
7. **File Format**: JSON files use 2-space indentation for readability
8. **Error Responses**: All errors return JSON with an "error" field and appropriate HTTP status code (400 validation, 404 missing resources, 422 business rule violations)
9. **CSRF Exemption**: API endpoints are exempt from CSRF protection for easier integration (suitable for API-only usage)

## Testing

Run automated tests:

```bash
python manage.py test -v 2
```

Current automated coverage includes:
- End-to-end happy path across user, team, board, task, and board closure flows
- Constraint checks: unique user name, unique board name (within team), 50-user cap, immutable user name, string type/emptiness validation
- Business rules: admin cannot be removed, cannot close board with incomplete tasks, cannot add task to closed board, assignee must be a team member
- Board listing semantics: returns only OPEN boards for a team
- Persistence behavior: JSON files are created and written in the configured db directory

Manual API verification can also be done using:
- **cURL** (examples above)
- **Postman** or similar API testing tools
- **Python requests library**
- **Browser** for GET requests

## Requirement Mapping

- **Django implementation**: Implemented using Django project/app structure with URL routing and JSON HTTP views.
- **Use case coverage**: User, team, board, task, status update, and board export APIs are implemented.
- **JSON input/output**: Manager methods accept JSON strings and return JSON string responses; HTTP endpoints expose JSON.
- **Validation and constraints**: Required fields, lengths, uniqueness, existence checks, and business rules are enforced.
- **Local file persistence**: Data is stored as JSON in `db/` through `FileStorage`.
- **Modularity and abstractions**: Storage, validation, business logic, and HTTP layers are separated.
- **Edge cases**: Covered by automated tests and mapped to explicit validation errors.
- **Documentation**: This README documents setup, architecture, API contracts, assumptions, and testing.

## Runtime and Simplicity Notes

- Runtime is optimized for assignment-scale local usage with straightforward in-memory filtering over JSON records.
- The design intentionally favors clarity and simplicity over heavy optimization to keep the code easy to reason about.
- File operations use a process-level lock, and write paths are executed atomically within a single lock acquisition.

## Key Features

- Thread-safe JSON file storage with atomic CRUD writes
- Comprehensive input validation
- Clear error messages with HTTP status codes
- Creative board export with formatted text output
- Separation of concerns (storage, business logic, HTTP layer)
- Extensible architecture for future enhancements