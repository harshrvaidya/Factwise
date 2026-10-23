import json
from typing import List, Dict, Any
from user_base import UserBase
from persistence import (
    load_users, save_users, find_user_by_id, find_user_by_name,
    get_user_teams, find_team_by_id, generate_id, get_current_time,
    validate_user_name, validate_display_name
)


class User(UserBase):
    def create_user(self, request: str) -> str:
        try:
            data = json.loads(request)
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON format")

        name = data.get("name", "").strip()
        display_name = data.get("display_name", "").strip()

        if not name:
            raise ValueError("User name is required")
        if not display_name:
            raise ValueError("Display name is required")

        validate_user_name(name)
        validate_display_name(display_name)

        if find_user_by_name(name):
            raise ValueError("User name must be unique")

        user_id = generate_id()
        creation_time = get_current_time()

        user = {
            "id": user_id,
            "name": name,
            "display_name": display_name,
            "creation_time": creation_time
        }

        users = load_users()
        users.append(user)
        save_users(users)

        return json.dumps({"id": user_id})

    def list_users(self) -> str:
        users = load_users()
        result = []
        for user in users:
            result.append({
                "name": user["name"],
                "display_name": user["display_name"],
                "creation_time": user["creation_time"]
            })
        return json.dumps(result)

    def describe_user(self, request: str) -> str:
        try:
            data = json.loads(request)
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON format")

        user_id = data.get("id", "").strip()
        if not user_id:
            raise ValueError("User ID is required")

        user = find_user_by_id(user_id)
        if not user:
            raise ValueError("User not found")

        return json.dumps({
            "name": user["name"],
            "description": user["display_name"],
            "creation_time": user["creation_time"]
        })

    def update_user(self, request: str) -> str:
        try:
            data = json.loads(request)
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON format")

        user_id = data.get("id", "").strip()
        user_data = data.get("user", {})

        if not user_id:
            raise ValueError("User ID is required")

        user = find_user_by_id(user_id)
        if not user:
            raise ValueError("User not found")

        name = user_data.get("name", "").strip()
        display_name = user_data.get("display_name", "").strip()

        if name and name != user["name"]:
            raise ValueError("User name cannot be updated")

        if display_name:
            validate_display_name(display_name, 128)
            user["display_name"] = display_name

        users = load_users()
        for i, u in enumerate(users):
            if u["id"] == user_id:
                users[i] = user
                break
        save_users(users)

        return json.dumps({})

    def get_user_teams(self, request: str) -> str:
        try:
            data = json.loads(request)
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON format")

        user_id = data.get("id", "").strip()
        if not user_id:
            raise ValueError("User ID is required")

        user = find_user_by_id(user_id)
        if not user:
            raise ValueError("User not found")

        team_ids = get_user_teams(user_id)
        teams = []
        for team_id in team_ids:
            team = find_team_by_id(team_id)
            if team:
                teams.append({
                    "name": team["name"],
                    "description": team["description"],
                    "creation_time": team["creation_time"]
                })

        return json.dumps(teams)