
import json
import uuid

from planner.teams import TeamManager
from planner.users import UserManager
from planner.boards import BoardManager
from planner.storage import read_data

users = UserManager()
teams = TeamManager()
boards = BoardManager()

# 1. Reuse an existing user or create a new one.
stored_users = read_data("users.json")

if stored_users:
    admin_id = next(iter(stored_users))
else:
    user_response = users.create_user(json.dumps({
        "name": "board_admin_" + uuid.uuid4().hex[:8],
        "display_name": "Board Admin"
    }))
    admin_id = json.loads(user_response)["id"]

print("Admin user ID:", admin_id)

# 2. Create a uniquely named team.
suffix = uuid.uuid4().hex[:8]

team_response = teams.create_team(json.dumps({
    "name": f"Board Team {suffix}",
    "description": "Team for board testing",
    "admin": admin_id
}))

team_id = json.loads(team_response)["id"]
print("Created team:", team_response)

# 3. Create a board for that team.
board_response = boards.create_board(json.dumps({
    "name": f"Sprint {suffix}",
    "description": "First sprint",
    "team_id": team_id
}))

board_id = json.loads(board_response)["id"]
print("Created board:", board_response)

# 4. List open boards.
print("Open boards:", boards.list_boards(json.dumps({
    "id": team_id
})))

# 5. Add a task assigned to the admin.
task_response = boards.add_task(json.dumps({
    "board_id": board_id,
    "title": "Implement login API",
    "description": "Create and test the login endpoint",
    "user_id": admin_id
}))

task_id = json.loads(task_response)["id"]
print("Created task:", task_response)

# 6. Mark the task as complete.
status_response = boards.update_task_status(json.dumps({
    "id": task_id,
    "status": "COMPLETE"
}))

print("Task status update:", status_response)

# 7. Export the board report.
export_response = boards.export_board(json.dumps({
    "id": board_id
}))

print("Export:", export_response)

# 8. Close the board after all tasks are complete.
close_response = boards.close_board(json.dumps({
    "id": board_id
}))

print("Close board:", close_response)

# 9. Verify the board no longer appears in open boards.
print("Open boards after closing:", boards.list_boards(json.dumps({
    "id": team_id
})))
