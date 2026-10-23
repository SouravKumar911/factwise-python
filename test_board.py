
import json
import uuid

from user import User
from team import Team
from project_board import ProjectBoard

user_api = User()
team_api = Team()
board_api = ProjectBoard()

suffix = uuid.uuid4().hex[:6]

# 1. Create a user.
user_response = user_api.create_user(json.dumps({
    "name": f"developer_{suffix}",
    "display_name": "Python Developer"
}))
user_id = json.loads(user_response)["id"]
print("User created:", user_response)

# 2. Create a team with this user as admin.
team_response = team_api.create_team(json.dumps({
    "name": f"Development Team {suffix}",
    "description": "Team for project development",
    "admin": user_id
}))
team_id = json.loads(team_response)["id"]
print("Team created:", team_response)

# 3. Create a project board.
board_response = board_api.create_board(json.dumps({
    "name": "Website Development",
    "description": "Tasks for building a website",
    "team_id": team_id
}))
board_id = json.loads(board_response)["id"]
print("Board created:", board_response)

# 4. Add a task to the board.
task_response = board_api.add_task(json.dumps({
    "board_id": board_id,
    "title": "Create Homepage",
    "description": "Build the main website homepage",
    "user_id": user_id
}))
task_id = json.loads(task_response)["id"]
print("Task created:", task_response)

# 5. List open boards for this team.
print("Open boards:", board_api.list_boards(
    json.dumps({"id": team_id})
))

# 6. Mark the task as complete.
print("Update task:", board_api.update_task_status(json.dumps({
    "id": task_id,
    "status": "COMPLETE"
})))

# 7. Close the board.
print("Close board:", board_api.close_board(json.dumps({
    "id": board_id
})))

# 8. Export the board to a text file.
print("Export board:", board_api.export_board(json.dumps({
    "id": board_id
})))
