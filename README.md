# Team Project Planner Tool

A Django-based API tool for managing users, teams, and project boards with tasks. Implements file-based persistence using JSON files.

## Architecture

### Design Decisions

1. **File-based Persistence**: Used JSON files in the `db/` directory for simplicity and portability. Each entity (users, teams, boards, tasks, team_users) has its own JSON file.

2. **Django Framework**: Used Django as required. The implementation follows Django conventions but keeps business logic in plain Python classes for testability.

3. **Unique Constraints**: Enforced uniqueness at the application level:
   - User names must be unique
   - Team names must be unique
   - Board names must be unique within a team
   - Task titles must be unique within a board

4. **Validation**: All constraints from the problem statement are validated with appropriate error messages.

5. **ID Generation**: Used UUID4 for generating unique identifiers across all entities.

6. **Timestamps**: Used ISO 8601 format (ISO 8601) for all datetime fields.

### Project Structure

```
factwise-python/
├── user_base.py          # Base interface for user management
├── team_base.py          # Base interface for team management
├── project_board_base.py # Base interface for board/task management
├── user.py               # Concrete User implementation
├── team.py               # Concrete Team implementation
├── project_board.py      # Concrete ProjectBoard implementation
├── persistence.py        # File-based persistence utilities
├── requirements.txt      # Django dependency
├── db/                   # JSON data files (auto-created)
│   ├── users.json
│   ├── teams.json
│   ├── boards.json
│   ├── tasks.json
│   └── team_users.json
└── out/                  # Export files (auto-created)
```

## API Implementation

### User Management (`user.py`)

| Method | Description |
|--------|-------------|
| `create_user(request)` | Creates a user with unique name, display_name (max 64 chars each) |
| `list_users()` | Lists all users with name, display_name, creation_time |
| `describe_user(request)` | Returns user details by ID |
| `update_user(request)` | Updates display_name (max 128 chars), name cannot change |
| `get_user_teams(request)` | Lists teams user belongs to |

### Team Management (`team.py`)

| Method | Description |
|--------|-------------|
| `create_team(request)` | Creates team with name, description, admin (max 64/128 chars) |
| `list_teams()` | Lists all teams with name, description, creation_time, admin |
| `describe_team(request)` | Returns team details by ID |
| `update_team(request)` | Updates name, description, admin (name must stay unique) |
| `add_users_to_team(request)` | Adds users to team (max 50 total) |
| `remove_users_from_team(request)` | Removes users from team (max 50 at once) |
| `list_team_users(request)` | Lists all users in a team |

### Project Board Management (`project_board.py`)

| Method | Description |
|--------|-------------|
| `create_board(request)` | Creates board for a team (name unique per team, max 64/128 chars) |
| `close_board(request)` | Closes board (only if all tasks COMPLETE) |
| `add_task(request)` | Adds task to OPEN board (title unique per board, max 64/128 chars) |
| `update_task_status(request)` | Updates task status (OPEN/IN_PROGRESS/COMPLETE) |
| `list_boards(request)` | Lists OPEN boards for a team |
| `export_board(request)` | Exports board with tasks to formatted text file in `out/` |

## Data Models

### User
```json
{
  "id": "uuid",
  "name": "string (unique, max 64)",
  "display_name": "string (max 64)",
  "creation_time": "ISO 8601 datetime"
}
```

### Team
```json
{
  "id": "uuid",
  "name": "string (unique, max 64)",
  "description": "string (max 128)",
  "admin": "user_id",
  "creation_time": "ISO 8601 datetime"
}
```

### Board
```json
{
  "id": "uuid",
  "name": "string (unique per team, max 64)",
  "description": "string (max 128)",
  "team_id": "team_id",
  "creation_time": "ISO 8601 datetime",
  "status": "OPEN|CLOSED",
  "end_time": "ISO 8601 datetime|null"
}
```

### Task
```json
{
  "id": "uuid",
  "title": "string (unique per board, max 64)",
  "description": "string (max 128)",
  "user_id": "user_id",
  "board_id": "board_id",
  "creation_time": "ISO 8601 datetime",
  "status": "OPEN|IN_PROGRESS|COMPLETE"
}
```

## Assumptions

1. **Admin User**: When creating a team, the admin must be an existing user. The admin is automatically added to the team.

2. **Task Assignment**: Tasks can only be assigned to users who are members of the team that owns the board.

3. **Board Status**: Boards start as OPEN. Can only be closed when all tasks are COMPLETE.

4. **Task Status**: Tasks start as OPEN. Valid transitions: OPEN → IN_PROGRESS → COMPLETE.

5. **Export Format**: Exports create a human-readable text file in the `out/` directory with board details and all tasks.

6. **Error Handling**: All methods raise `ValueError` with descriptive messages for invalid inputs or constraint violations.

## Running the Project

```bash
# Install dependencies
pip install -r requirements.txt

# The modules can be imported and used directly:
from user import User
from team import Team
from project_board import ProjectBoard

user_api = User()
team_api = Team()
board_api = ProjectBoard()

# Example usage:
# user_api.create_user('{"name": "john", "display_name": "John Doe"}')
```

## Testing

All implementations handle:
- Invalid JSON input
- Missing required fields
- Constraint violations (length, uniqueness, max limits)
- Non-existent entity references
- Business rule violations (closed boards, incomplete tasks, etc.)

## Complexity

- **Time**: O(n) for most operations where n is the number of entities (file-based)
- **Space**: O(n) for storing all entities in JSON files
- Suitable for small to medium datasets as specified in requirements