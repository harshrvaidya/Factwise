import json
import os
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional
from pathlib import Path

DB_DIR = Path(__file__).parent / "db"
DB_DIR.mkdir(exist_ok=True)

USER_FILE = DB_DIR / "users.json"
TEAM_FILE = DB_DIR / "teams.json"
BOARD_FILE = DB_DIR / "boards.json"
TASK_FILE = DB_DIR / "tasks.json"
TEAM_USERS_FILE = DB_DIR / "team_users.json"


def _read_json(file_path: Path) -> List[Dict[str, Any]]:
    if not file_path.exists():
        return []
    with open(file_path, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def _write_json(file_path: Path, data: List[Dict[str, Any]]) -> None:
    with open(file_path, "w") as f:
        json.dump(data, f, indent=2, default=str)


def generate_id() -> str:
    return str(uuid.uuid4())


def get_current_time() -> str:
    return datetime.now().isoformat()


def load_users() -> List[Dict[str, Any]]:
    return _read_json(USER_FILE)


def save_users(users: List[Dict[str, Any]]) -> None:
    _write_json(USER_FILE, users)


def load_teams() -> List[Dict[str, Any]]:
    return _read_json(TEAM_FILE)


def save_teams(teams: List[Dict[str, Any]]) -> None:
    _write_json(TEAM_FILE, teams)


def load_boards() -> List[Dict[str, Any]]:
    return _read_json(BOARD_FILE)


def save_boards(boards: List[Dict[str, Any]]) -> None:
    _write_json(BOARD_FILE, boards)


def load_tasks() -> List[Dict[str, Any]]:
    return _read_json(TASK_FILE)


def save_tasks(tasks: List[Dict[str, Any]]) -> None:
    _write_json(TASK_FILE, tasks)


def load_team_users() -> List[Dict[str, Any]]:
    return _read_json(TEAM_USERS_FILE)


def save_team_users(team_users: List[Dict[str, Any]]) -> None:
    _write_json(TEAM_USERS_FILE, team_users)


def find_user_by_id(user_id: str) -> Optional[Dict[str, Any]]:
    users = load_users()
    for user in users:
        if user["id"] == user_id:
            return user
    return None


def find_user_by_name(name: str) -> Optional[Dict[str, Any]]:
    users = load_users()
    for user in users:
        if user["name"] == name:
            return user
    return None


def find_team_by_id(team_id: str) -> Optional[Dict[str, Any]]:
    teams = load_teams()
    for team in teams:
        if team["id"] == team_id:
            return team
    return None


def find_team_by_name(name: str) -> Optional[Dict[str, Any]]:
    teams = load_teams()
    for team in teams:
        if team["name"] == name:
            return team
    return None


def find_board_by_id(board_id: str) -> Optional[Dict[str, Any]]:
    boards = load_boards()
    for board in boards:
        if board["id"] == board_id:
            return board
    return None


def find_board_by_name_and_team(name: str, team_id: str) -> Optional[Dict[str, Any]]:
    boards = load_boards()
    for board in boards:
        if board["name"] == name and board["team_id"] == team_id:
            return board
    return None


def find_task_by_id(task_id: str) -> Optional[Dict[str, Any]]:
    tasks = load_tasks()
    for task in tasks:
        if task["id"] == task_id:
            return task
    return None


def find_task_by_title_and_board(title: str, board_id: str) -> Optional[Dict[str, Any]]:
    tasks = load_tasks()
    for task in tasks:
        if task["title"] == title and task["board_id"] == board_id:
            return task
    return None


def get_team_user_ids(team_id: str) -> List[str]:
    team_users = load_team_users()
    return [tu["user_id"] for tu in team_users if tu["team_id"] == team_id]


def get_user_teams(user_id: str) -> List[str]:
    team_users = load_team_users()
    return [tu["team_id"] for tu in team_users if tu["user_id"] == user_id]


def add_user_to_team(team_id: str, user_id: str) -> None:
    team_users = load_team_users()
    for tu in team_users:
        if tu["team_id"] == team_id and tu["user_id"] == user_id:
            return
    team_users.append({"team_id": team_id, "user_id": user_id})
    save_team_users(team_users)


def remove_user_from_team(team_id: str, user_id: str) -> None:
    team_users = load_team_users()
    team_users = [tu for tu in team_users if not (tu["team_id"] == team_id and tu["user_id"] == user_id)]
    save_team_users(team_users)


def validate_user_name(name: str) -> None:
    if len(name) > 64:
        raise ValueError("User name cannot exceed 64 characters")


def validate_display_name(display_name: str, max_len: int = 64) -> None:
    if len(display_name) > max_len:
        raise ValueError(f"Display name cannot exceed {max_len} characters")


def validate_team_name(name: str) -> None:
    if len(name) > 64:
        raise ValueError("Team name cannot exceed 64 characters")


def validate_team_description(description: str) -> None:
    if len(description) > 128:
        raise ValueError("Team description cannot exceed 128 characters")


def validate_board_name(name: str) -> None:
    if len(name) > 64:
        raise ValueError("Board name cannot exceed 64 characters")


def validate_board_description(description: str) -> None:
    if len(description) > 128:
        raise ValueError("Board description cannot exceed 128 characters")


def validate_task_title(title: str) -> None:
    if len(title) > 64:
        raise ValueError("Task title cannot exceed 64 characters")


def validate_task_description(description: str) -> None:
    if len(description) > 128:
        raise ValueError("Task description cannot exceed 128 characters")


def validate_task_status(status: str) -> None:
    valid_statuses = ["OPEN", "IN_PROGRESS", "COMPLETE"]
    if status not in valid_statuses:
        raise ValueError(f"Invalid status. Must be one of: {', '.join(valid_statuses)}")