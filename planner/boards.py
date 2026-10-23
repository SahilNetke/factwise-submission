
import json
import uuid
from datetime import datetime, timezone

from project_board_base import ProjectBoardBase
from planner.storage import read_data, write_data, OUT_DIR
from planner.users import parse_request, timestamp


class BoardManager(ProjectBoardBase):

    def create_board(self, request: str):
        data = parse_request(request)

        name = data.get("name")
        description = data.get("description")
        team_id = data.get("team_id")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Board name is required")
        if not isinstance(description, str):
            raise ValueError("Description is required")
        if not isinstance(team_id, str) or not team_id:
            raise ValueError("Team ID is required")

        name = name.strip()
        description = description.strip()

        if len(name) > 64:
            raise ValueError("Board name cannot exceed 64 characters")
        if len(description) > 128:
            raise ValueError("Description cannot exceed 128 characters")

        teams = read_data("teams.json")
        if team_id not in teams:
            raise ValueError("Team not found")

        boards = read_data("boards.json")
        if any(
            b["team_id"] == team_id and b["name"] == name
            for b in boards.values()
        ):
            raise ValueError("Board name already exists for this team")

        board_id = str(uuid.uuid4())
        boards[board_id] = {
            "id": board_id,
            "name": name,
            "description": description,
            "team_id": team_id,
            "creation_time": timestamp(),
            "end_time": None,
            "status": "OPEN",
            "tasks": {}
        }

        write_data("boards.json", boards)
        return json.dumps({"id": board_id})

    def close_board(self, request: str) -> str:
        data = parse_request(request)
        boards = read_data("boards.json")
        board = boards.get(data.get("id"))

        if board is None:
            raise ValueError("Board not found")
        if board["status"] == "CLOSED":
            raise ValueError("Board is already closed")

        if any(
            task["status"] != "COMPLETE"
            for task in board["tasks"].values()
        ):
            raise ValueError("All tasks must be COMPLETE before closing")

        board["status"] = "CLOSED"
        board["end_time"] = timestamp()
        write_data("boards.json", boards)

        return json.dumps({"message": "Board closed successfully"})

    def add_task(self, request: str) -> str:
        data = parse_request(request)

        # The base interface omits board_id from the example.
        # Accept board_id explicitly, or infer it when only one
        # OPEN board exists. Document this assumption in README.
        board_id = data.get("board_id")
        boards = read_data("boards.json")

        if board_id is None:
            open_ids = [
                bid for bid, board in boards.items()
                if board["status"] == "OPEN"
            ]
            if len(open_ids) != 1:
                raise ValueError(
                    "Provide board_id when zero or multiple OPEN boards exist"
                )
            board_id = open_ids[0]

        board = boards.get(board_id)
        if board is None:
            raise ValueError("Board not found")
        if board["status"] != "OPEN":
            raise ValueError("Tasks can only be added to OPEN boards")

        title = data.get("title")
        description = data.get("description")
        user_id = data.get("user_id")

        if not isinstance(title, str) or not title.strip():
            raise ValueError("Task title is required")
        if not isinstance(description, str):
            raise ValueError("Description is required")
        if not isinstance(user_id, str) or not user_id:
            raise ValueError("User ID is required")

        title = title.strip()
        description = description.strip()

        if len(title) > 64:
            raise ValueError("Task title cannot exceed 64 characters")
        if len(description) > 128:
            raise ValueError("Description cannot exceed 128 characters")

        users = read_data("users.json")
        teams = read_data("teams.json")
        team = teams[board["team_id"]]

        if user_id not in users:
            raise ValueError("User not found")
        if user_id not in team["users"]:
            raise ValueError("Assigned user must belong to the board's team")

        if any(
            task["title"] == title
            for task in board["tasks"].values()
        ):
            raise ValueError("Task title already exists on this board")

        task_id = str(uuid.uuid4())
        board["tasks"][task_id] = {
            "id": task_id,
            "title": title,
            "description": description,
            "user_id": user_id,
            "creation_time": timestamp(),
            "status": "OPEN"
        }

        write_data("boards.json", boards)
        return json.dumps({"id": task_id})

    def update_task_status(self, request: str):
        data = parse_request(request)
        task_id = data.get("id")
        status = data.get("status")

        if status not in {"OPEN", "IN_PROGRESS", "COMPLETE"}:
            raise ValueError("Invalid task status")

        boards = read_data("boards.json")

        for board in boards.values():
            if task_id in board["tasks"]:
                if board["status"] != "OPEN":
                    raise ValueError("Board is closed")

                board["tasks"][task_id]["status"] = status
                write_data("boards.json", boards)
                return json.dumps({"message": "Task status updated"})

        raise ValueError("Task not found")

    def list_boards(self, request: str) -> str:
        data = parse_request(request)
        team_id = data.get("id")
        teams = read_data("teams.json")

        if team_id not in teams:
            raise ValueError("Team not found")

        boards = read_data("boards.json")

        result = [
            {"id": bid, "name": board["name"]}
            for bid, board in boards.items()
            if board["team_id"] == team_id
            and board["status"] == "OPEN"
        ]

        return json.dumps(result)

    def export_board(self, request: str) -> str:
        data = parse_request(request)
        boards = read_data("boards.json")
        board = boards.get(data.get("id"))

        if board is None:
            raise ValueError("Board not found")

        users = read_data("users.json")
        team = read_data("teams.json").get(board["team_id"], {})

        lines = [
            "=" * 60,
            f"PROJECT BOARD: {board['name']}",
            "=" * 60,
            f"Description: {board['description']}",
            f"Team: {team.get('name', 'Unknown')}",
            f"Status: {board['status']}",
            f"Created: {board['creation_time']}",
            f"Ended: {board['end_time'] or 'Not closed'}",
            "",
            "TASKS",
            "-" * 60
        ]

        for task in board["tasks"].values():
            assigned = users.get(task["user_id"], {})
            lines.extend([
                f"Task: {task['title']}",
                f"Description: {task['description']}",
                f"Assigned to: {assigned.get('display_name', 'Unknown')}",
                f"Status: {task['status']}",
                f"Created: {task['creation_time']}",
                "-" * 60
            ])

        filename = f"board_{board['id']}.txt"
        (OUT_DIR / filename).write_text(
            "\n".join(lines) + "\n", encoding="utf-8"
        )

        return json.dumps({"out_file": filename})
