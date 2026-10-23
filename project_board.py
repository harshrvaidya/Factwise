import json
import os
from typing import List, Dict, Any
from project_board_base import ProjectBoardBase
from persistence import (
    load_boards, save_boards, load_tasks, save_tasks, load_team_users,
    find_board_by_id, find_board_by_name_and_team, find_task_by_id,
    find_task_by_title_and_board, find_team_by_id, find_user_by_id,
    get_team_user_ids, generate_id, get_current_time,
    validate_board_name, validate_board_description,
    validate_task_title, validate_task_description, validate_task_status
)


class ProjectBoard(ProjectBoardBase):
    def create_board(self, request: str) -> str:
        try:
            data = json.loads(request)
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON format")

        name = data.get("name", "").strip()
        description = data.get("description", "").strip()
        team_id = data.get("team_id", "").strip()
        creation_time = data.get("creation_time", "").strip()

        if not name:
            raise ValueError("Board name is required")
        if not description:
            raise ValueError("Board description is required")
        if not team_id:
            raise ValueError("Team ID is required")

        validate_board_name(name)
        validate_board_description(description)

        team = find_team_by_id(team_id)
        if not team:
            raise ValueError("Team not found")

        if find_board_by_name_and_team(name, team_id):
            raise ValueError("Board name must be unique for a team")

        if not creation_time:
            creation_time = get_current_time()

        board_id = generate_id()

        board = {
            "id": board_id,
            "name": name,
            "description": description,
            "team_id": team_id,
            "creation_time": creation_time,
            "status": "OPEN",
            "end_time": None
        }

        boards = load_boards()
        boards.append(board)
        save_boards(boards)

        return json.dumps({"id": board_id})

    def close_board(self, request: str) -> str:
        try:
            data = json.loads(request)
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON format")

        board_id = data.get("id", "").strip()
        if not board_id:
            raise ValueError("Board ID is required")

        board = find_board_by_id(board_id)
        if not board:
            raise ValueError("Board not found")

        if board["status"] == "CLOSED":
            raise ValueError("Board is already closed")

        tasks = load_tasks()
        board_tasks = [t for t in tasks if t["board_id"] == board_id]
        
        for task in board_tasks:
            if task["status"] != "COMPLETE":
                raise ValueError("Cannot close board with incomplete tasks")

        board["status"] = "CLOSED"
        board["end_time"] = get_current_time()

        boards = load_boards()
        for i, b in enumerate(boards):
            if b["id"] == board_id:
                boards[i] = board
                break
        save_boards(boards)

        return json.dumps({})

    def add_task(self, request: str) -> str:
        try:
            data = json.loads(request)
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON format")

        title = data.get("title", "").strip()
        description = data.get("description", "").strip()
        user_id = data.get("user_id", "").strip()
        creation_time = data.get("creation_time", "").strip()

        if not title:
            raise ValueError("Task title is required")
        if not description:
            raise ValueError("Task description is required")
        if not user_id:
            raise ValueError("User ID is required")

        validate_task_title(title)
        validate_task_description(description)

        board_id = data.get("board_id", "").strip()
        if not board_id:
            raise ValueError("Board ID is required")

        board = find_board_by_id(board_id)
        if not board:
            raise ValueError("Board not found")

        if board["status"] != "OPEN":
            raise ValueError("Can only add task to an OPEN board")

        team_id = board["team_id"]
        team_user_ids = get_team_user_ids(team_id)
        if user_id not in team_user_ids:
            raise ValueError("User must be a member of the team to be assigned a task")

        if find_task_by_title_and_board(title, board_id):
            raise ValueError("Task title must be unique for a board")

        if not creation_time:
            creation_time = get_current_time()

        task_id = generate_id()

        task = {
            "id": task_id,
            "title": title,
            "description": description,
            "user_id": user_id,
            "board_id": board_id,
            "creation_time": creation_time,
            "status": "OPEN"
        }

        tasks = load_tasks()
        tasks.append(task)
        save_tasks(tasks)

        return json.dumps({"id": task_id})

    def update_task_status(self, request: str) -> str:
        try:
            data = json.loads(request)
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON format")

        task_id = data.get("id", "").strip()
        status = data.get("status", "").strip()

        if not task_id:
            raise ValueError("Task ID is required")
        if not status:
            raise ValueError("Status is required")

        validate_task_status(status)

        task = find_task_by_id(task_id)
        if not task:
            raise ValueError("Task not found")

        board = find_board_by_id(task["board_id"])
        if board and board["status"] == "CLOSED":
            raise ValueError("Cannot update task in a closed board")

        task["status"] = status

        tasks = load_tasks()
        for i, t in enumerate(tasks):
            if t["id"] == task_id:
                tasks[i] = task
                break
        save_tasks(tasks)

        return json.dumps({})

    def list_boards(self, request: str) -> str:
        try:
            data = json.loads(request)
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON format")

        team_id = data.get("id", "").strip()
        if not team_id:
            raise ValueError("Team ID is required")

        team = find_team_by_id(team_id)
        if not team:
            raise ValueError("Team not found")

        boards = load_boards()
        result = []
        for board in boards:
            if board["team_id"] == team_id and board["status"] == "OPEN":
                result.append({
                    "id": board["id"],
                    "name": board["name"]
                })

        return json.dumps(result)

    def export_board(self, request: str) -> str:
        try:
            data = json.loads(request)
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON format")

        board_id = data.get("id", "").strip()
        if not board_id:
            raise ValueError("Board ID is required")

        board = find_board_by_id(board_id)
        if not board:
            raise ValueError("Board not found")

        tasks = load_tasks()
        board_tasks = [t for t in tasks if t["board_id"] == board_id]

        out_dir = os.path.join(os.path.dirname(__file__), "out")
        os.makedirs(out_dir, exist_ok=True)

        out_file = f"board_{board_id}.txt"
        out_path = os.path.join(out_dir, out_file)

        with open(out_path, "w") as f:
            f.write("=" * 60 + "\n")
            f.write(f"BOARD EXPORT: {board['name']}\n")
            f.write("=" * 60 + "\n\n")
            f.write(f"Board ID: {board['id']}\n")
            f.write(f"Description: {board['description']}\n")
            f.write(f"Team ID: {board['team_id']}\n")
            f.write(f"Status: {board['status']}\n")
            f.write(f"Created: {board['creation_time']}\n")
            if board.get("end_time"):
                f.write(f"Closed: {board['end_time']}\n")
            f.write("\n" + "-" * 60 + "\n")
            f.write("TASKS\n")
            f.write("-" * 60 + "\n\n")

            if not board_tasks:
                f.write("No tasks found.\n")
            else:
                for i, task in enumerate(board_tasks, 1):
                    user = find_user_by_id(task["user_id"])
                    user_name = user["name"] if user else "Unknown"
                    f.write(f"Task #{i}\n")
                    f.write(f"  ID: {task['id']}\n")
                    f.write(f"  Title: {task['title']}\n")
                    f.write(f"  Description: {task['description']}\n")
                    f.write(f"  Assigned To: {user_name} ({task['user_id']})\n")
                    f.write(f"  Status: {task['status']}\n")
                    f.write(f"  Created: {task['creation_time']}\n")
                    f.write("\n")

            f.write("=" * 60 + "\n")
            f.write(f"Total Tasks: {len(board_tasks)}\n")
            open_count = sum(1 for t in board_tasks if t["status"] == "OPEN")
            in_progress_count = sum(1 for t in board_tasks if t["status"] == "IN_PROGRESS")
            complete_count = sum(1 for t in board_tasks if t["status"] == "COMPLETE")
            f.write(f"  OPEN: {open_count}\n")
            f.write(f"  IN_PROGRESS: {in_progress_count}\n")
            f.write(f"  COMPLETE: {complete_count}\n")
            f.write("=" * 60 + "\n")

        return json.dumps({"out_file": out_file})