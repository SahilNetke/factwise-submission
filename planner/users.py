import json
import uuid
from datetime import datetime, timezone

from user_base import UserBase
from planner.storage import read_data, write_data


def parse_request(request):
    try:
        data = json.loads(request)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("Request must be valid JSON") from exc

    if not isinstance(data, dict):
        raise ValueError("Request must be a JSON object")

    return data


def timestamp():
    return datetime.now(timezone.utc).isoformat()


class UserManager(UserBase):

    def create_user(self, request: str) -> str:
        data = parse_request(request)

        name = data.get("name")
        display_name = data.get("display_name")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Name is required")

        if not isinstance(display_name, str) or not display_name.strip():
            raise ValueError("Display name is required")

        name = name.strip()
        display_name = display_name.strip()

        if len(name) > 64:
            raise ValueError("Name cannot exceed 64 characters")

        if len(display_name) > 64:
            raise ValueError("Display name cannot exceed 64 characters")

        users = read_data("users.json")

        if any(user["name"] == name for user in users.values()):
            raise ValueError("Username already exists")

        user_id = str(uuid.uuid4())

        users[user_id] = {
            "id": user_id,
            "name": name,
            "display_name": display_name,
            "creation_time": timestamp()
        }

        write_data("users.json", users)

        return json.dumps({"id": user_id})

    def list_users(self) -> str:
        users = read_data("users.json")

        result = [
            {
                "name": user["name"],
                "display_name": user["display_name"],
                "creation_time": user["creation_time"]
            }
            for user in users.values()
        ]

        return json.dumps(result)

    def describe_user(self, request: str) -> str:
        data = parse_request(request)
        user_id = data.get("id")

        users = read_data("users.json")
        user = users.get(user_id)

        if user is None:
            raise ValueError("User not found")

        # The base interface requests a description, but user creation
        # does not accept one. Use display_name as the documented fallback.
        result = {
            "name": user["name"],
            "description": user["display_name"],
            "creation_time": user["creation_time"]
        }

        return json.dumps(result)

    def update_user(self, request: str) -> str:
        data = parse_request(request)

        user_id = data.get("id")
        changes = data.get("user")

        if not isinstance(changes, dict):
            raise ValueError("'user' must be a JSON object")

        users = read_data("users.json")

        if user_id not in users:
            raise ValueError("User not found")

        # Username cannot be changed.
        if "name" in changes and changes["name"] != users[user_id]["name"]:
            raise ValueError("Username cannot be updated")

        if "display_name" in changes:
            display_name = changes["display_name"]

            if not isinstance(display_name, str) or not display_name.strip():
                raise ValueError("Display name is required")

            display_name = display_name.strip()

            if len(display_name) > 128:
                raise ValueError("Display name cannot exceed 128 characters")

            users[user_id]["display_name"] = display_name

        write_data("users.json", users)

        return json.dumps({"message": "User updated successfully"})

    def get_user_teams(self, request: str) -> str:
        data = parse_request(request)
        user_id = data.get("id")

        users = read_data("users.json")

        if user_id not in users:
            raise ValueError("User not found")

        teams = read_data("teams.json")

        result = []

        for team in teams.values():
            if user_id in team.get("users", []):
                result.append({
                    "name": team["name"],
                    "description": team["description"],
                    "creation_time": team["creation_time"]
                })

        return json.dumps(result)
