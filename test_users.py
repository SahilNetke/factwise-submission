
import json
from planner.users import UserManager

manager = UserManager()

response = manager.create_user(json.dumps({
    "name": "rahul_test",
    "display_name": "Rahul Test"
}))

print("Created user:", response)
print("All users:", manager.list_users())

user_id = json.loads(response)["id"]

print("User details:", manager.describe_user(json.dumps({
    "id": user_id
})))

manager.update_user(json.dumps({
    "id": user_id,
    "user": {
        "display_name": "Rahul Updated"
    }
}))

print("Updated user:", manager.describe_user(json.dumps({
    "id": user_id
})))
