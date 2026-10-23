
import json
import uuid

from team_base import TeamBase
from planner.storage import read_data, write_data
from planner.users import parse_request, timestamp


class TeamManager(TeamBase):

    def create_team(self, request: str) -> str:
        data = parse_request(request)

        name = data.get("name")
        description = data.get("description")
        admin = data.get("admin")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Team name is required")
        if not isinstance(description, str):
            raise ValueError("Description is required")
        if not isinstance(admin, str) or not admin:
            raise ValueError("Admin user ID is required")

        name = name.strip()
        description = description.strip()

        if len(name) > 64:
            raise ValueError("Team name cannot exceed 64 characters")
        if len(description) > 128:
            raise ValueError("Description cannot exceed 128 characters")

        users = read_data("users.json")
        if admin not in users:
            raise ValueError("Admin user not found")

        teams = read_data("teams.json")
        if any(t["name"] == name for t in teams.values()):
            raise ValueError("Team name already exists")

        team_id = str(uuid.uuid4())
        teams[team_id] = {
            "id": team_id,
            "name": name,
            "description": description,
            "admin": admin,
            "users": [admin],
            "creation_time": timestamp()
        }

        write_data("teams.json", teams)
        return json.dumps({"id": team_id})

    def list_teams(self) -> str:
        teams = read_data("teams.json")
        return json.dumps([
            {
                "name": t["name"],
                "description": t["description"],
                "creation_time": t["creation_time"],
                "admin": t["admin"]
            }
            for t in teams.values()
        ])

    def describe_team(self, request: str) -> str:
        data = parse_request(request)
        teams = read_data("teams.json")
        team = teams.get(data.get("id"))

        if team is None:
            raise ValueError("Team not found")

        return json.dumps({
            "name": team["name"],
            "description": team["description"],
            "creation_time": team["creation_time"],
            "admin": team["admin"]
        })

    def update_team(self, request: str) -> str:
        data = parse_request(request)
        team_id = data.get("id")
        changes = data.get("team")

        if not isinstance(changes, dict):
            raise ValueError("'team' must be a JSON object")

        teams = read_data("teams.json")
        users = read_data("users.json")

        if team_id not in teams:
            raise ValueError("Team not found")

        team = teams[team_id]
        name = changes.get("name", team["name"])
        description = changes.get("description", team["description"])
        admin = changes.get("admin", team["admin"])

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Team name is required")
        if not isinstance(description, str):
            raise ValueError("Description must be a string")
        if len(name.strip()) > 64:
            raise ValueError("Team name cannot exceed 64 characters")
        if len(description.strip()) > 128:
            raise ValueError("Description cannot exceed 128 characters")
        if admin not in users:
            raise ValueError("Admin user not found")

        name = name.strip()
        if any(
            tid != team_id and t["name"] == name
            for tid, t in teams.items()
        ):
            raise ValueError("Team name already exists")

        team.update({
            "name": name,
            "description": description.strip(),
            "admin": admin
        })

        write_data("teams.json", teams)
        return json.dumps({"message": "Team updated successfully"})

    def add_users_to_team(self, request: str):
        data = parse_request(request)
        team_id = data.get("id")
        new_users = data.get("users")

        if not isinstance(new_users, list):
            raise ValueError("'users' must be a list")

        teams = read_data("teams.json")
        users = read_data("users.json")

        if team_id not in teams:
            raise ValueError("Team not found")

        for user_id in new_users:
            if not isinstance(user_id, str) or user_id not in users:
                raise ValueError(f"User not found: {user_id}")

        team = teams[team_id]
        combined = list(dict.fromkeys(team["users"] + new_users))

        if len(combined) > 50:
            raise ValueError("A team cannot contain more than 50 users")

        team["users"] = combined
        write_data("teams.json", teams)
        return json.dumps({"message": "Users added successfully"})

    def remove_users_from_team(self, request: str):
        data = parse_request(request)
        team_id = data.get("id")
        remove_users = data.get("users")

        if not isinstance(remove_users, list):
            raise ValueError("'users' must be a list")

        teams = read_data("teams.json")
        if team_id not in teams:
            raise ValueError("Team not found")

        team = teams[team_id]
        team["users"] = [
            uid for uid in team["users"] if uid not in remove_users
        ]

        write_data("teams.json", teams)
        return json.dumps({"message": "Users removed successfully"})

    def list_team_users(self, request: str):
        data = parse_request(request)
        teams = read_data("teams.json")
        users = read_data("users.json")

        team = teams.get(data.get("id"))
        if team is None:
            raise ValueError("Team not found")

        return json.dumps([
            {
                "id": uid,
                "name": users[uid]["name"],
                "display_name": users[uid]["display_name"]
            }
            for uid in team["users"] if uid in users
        ])
