
import json
from planner.teams import TeamManager
from planner.users import UserManager

users = UserManager()
teams = TeamManager()

# Create a unique admin user for this test
user_response = users.create_user(json.dumps({
    "name": "team_admin_001",
    "display_name": "Team Admin"
}))
admin_id = json.loads(user_response)["id"]

# Create a team
team_response = teams.create_team(json.dumps({
    "name": "Backend Team",
    "description": "FactWise assessment team",
    "admin": admin_id
}))
team_id = json.loads(team_response)["id"]

print("Created team:", team_response)
print("All teams:", teams.list_teams())
print("Team details:", teams.describe_team(json.dumps({
    "id": team_id
})))
print("Team members:", teams.list_team_users(json.dumps({
    "id": team_id
})))
