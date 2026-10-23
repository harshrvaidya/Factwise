import json
from typing import List, Dict, Any
from team_base import TeamBase
from persistence import (
    load_teams, save_teams, load_users, find_team_by_id, find_team_by_name,
    find_user_by_id, get_team_user_ids, add_user_to_team, remove_user_from_team,
    generate_id, get_current_time, validate_team_name, validate_team_description
)


class Team(TeamBase):
    def create_team(self, request: str) -> str:
        try:
            data = json.loads(request)
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON format")

        name = data.get("name", "").strip()
        description = data.get("description", "").strip()
        admin_id = data.get("admin", "").strip()

        if not name:
            raise ValueError("Team name is required")
        if not description:
            raise ValueError("Team description is required")
        if not admin_id:
            raise ValueError("Admin user ID is required")

        validate_team_name(name)
        validate_team_description(description)

        if find_team_by_name(name):
            raise ValueError("Team name must be unique")

        admin = find_user_by_id(admin_id)
        if not admin:
            raise ValueError("Admin user not found")

        team_id = generate_id()
        creation_time = get_current_time()

        team = {
            "id": team_id,
            "name": name,
            "description": description,
            "admin": admin_id,
            "creation_time": creation_time
        }

        teams = load_teams()
        teams.append(team)
        save_teams(teams)

        add_user_to_team(team_id, admin_id)

        return json.dumps({"id": team_id})

    def list_teams(self) -> str:
        teams = load_teams()
        result = []
        for team in teams:
            result.append({
                "name": team["name"],
                "description": team["description"],
                "creation_time": team["creation_time"],
                "admin": team["admin"]
            })
        return json.dumps(result)

    def describe_team(self, request: str) -> str:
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

        return json.dumps({
            "name": team["name"],
            "description": team["description"],
            "creation_time": team["creation_time"],
            "admin": team["admin"]
        })

    def update_team(self, request: str) -> str:
        try:
            data = json.loads(request)
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON format")

        team_id = data.get("id", "").strip()
        team_data = data.get("team", {})

        if not team_id:
            raise ValueError("Team ID is required")

        team = find_team_by_id(team_id)
        if not team:
            raise ValueError("Team not found")

        name = team_data.get("name", "").strip()
        description = team_data.get("description", "").strip()
        admin_id = team_data.get("admin", "").strip()

        if name and name != team["name"]:
            validate_team_name(name)
            if find_team_by_name(name):
                raise ValueError("Team name must be unique")
            team["name"] = name

        if description:
            validate_team_description(description)
            team["description"] = description

        if admin_id:
            admin = find_user_by_id(admin_id)
            if not admin:
                raise ValueError("Admin user not found")
            team["admin"] = admin_id

        teams = load_teams()
        for i, t in enumerate(teams):
            if t["id"] == team_id:
                teams[i] = team
                break
        save_teams(teams)

        return json.dumps({})

    def add_users_to_team(self, request: str) -> str:
        try:
            data = json.loads(request)
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON format")

        team_id = data.get("id", "").strip()
        user_ids = data.get("users", [])

        if not team_id:
            raise ValueError("Team ID is required")
        if not user_ids:
            raise ValueError("User IDs are required")

        team = find_team_by_id(team_id)
        if not team:
            raise ValueError("Team not found")

        current_users = get_team_user_ids(team_id)
        if len(current_users) + len(user_ids) > 50:
            raise ValueError("Cannot exceed 50 users per team")

        for user_id in user_ids:
            user_id = user_id.strip()
            if not user_id:
                continue
            user = find_user_by_id(user_id)
            if not user:
                raise ValueError(f"User {user_id} not found")
            add_user_to_team(team_id, user_id)

        return json.dumps({})

    def remove_users_from_team(self, request: str) -> str:
        try:
            data = json.loads(request)
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON format")

        team_id = data.get("id", "").strip()
        user_ids = data.get("users", [])

        if not team_id:
            raise ValueError("Team ID is required")
        if not user_ids:
            raise ValueError("User IDs are required")

        team = find_team_by_id(team_id)
        if not team:
            raise ValueError("Team not found")

        if len(user_ids) > 50:
            raise ValueError("Cannot remove more than 50 users at once")

        for user_id in user_ids:
            user_id = user_id.strip()
            if not user_id:
                continue
            remove_user_from_team(team_id, user_id)

        return json.dumps({})

    def list_team_users(self, request: str) -> str:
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

        user_ids = get_team_user_ids(team_id)
        users = []
        for user_id in user_ids:
            user = find_user_by_id(user_id)
            if user:
                users.append({
                    "id": user["id"],
                    "name": user["name"],
                    "display_name": user["display_name"]
                })

        return json.dumps(users)