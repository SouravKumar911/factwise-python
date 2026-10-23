
import json
import uuid

from user import User
from team import Team

user_api = User()
team_api = Team()

# Create unique usernames so the test can run repeatedly.
suffix = uuid.uuid4().hex[:6]

admin_response = user_api.create_user(json.dumps({
    "name": f"admin_{suffix}",
    "display_name": "Team Admin"
}))

member_response = user_api.create_user(json.dumps({
    "name": f"member_{suffix}",
    "display_name": "Team Member"
}))

admin_id = json.loads(admin_response)["id"]
member_id = json.loads(member_response)["id"]

# Create a team.
team_response = team_api.create_team(json.dumps({
    "name": f"Python Team {suffix}",
    "description": "A team for Python projects",
    "admin": admin_id
}))

team_id = json.loads(team_response)["id"]

print("Created team:", team_response)

# View team details.
print("Team details:", team_api.describe_team(
    json.dumps({"id": team_id})
))

# Add a member.
print("Add member:", team_api.add_users_to_team(json.dumps({
    "id": team_id,
    "users": [member_id]
})))

# List all team members.
print("Team members:", team_api.list_team_users(
    json.dumps({"id": team_id})
))

# List all teams.
print("All teams:", team_api.list_teams())

# Remove the member.
print("Remove member:", team_api.remove_users_from_team(json.dumps({
    "id": team_id,
    "users": [member_id]
})))

# Confirm that only the admin remains.
print("Members after removal:", team_api.list_team_users(
    json.dumps({"id": team_id})
))
