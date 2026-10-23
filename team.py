
import json
import uuid
from datetime import datetime, timezone

from team_base import TeamBase
from storage import read_data, write_data, parse_request, require_text


class Team(TeamBase):
    """Implementation of the team management APIs."""

    FILE_NAME = "teams.json"
    USER_FILE = "users.json"

    def _find_user(self, user_id, users):
        """Check whether a user exists."""
        return next(
            (user for user in users if user["id"] == user_id),
            None
        )

    def _find_team(self, team_id, teams):
        """Find a team using its ID."""
        return next(
            (team for team in teams if team["id"] == team_id),
            None
        )

    def create_team(self, request: str) -> str:
        data = parse_request(request)

        name = require_text(data, "name", 64)
        description = require_text(data, "description", 128)
        admin_id = data.get("admin")

        if not isinstance(admin_id, str) or not admin_id.strip():
            raise ValueError("A valid admin ID is required.")

        users = read_data(self.USER_FILE)

        if not self._find_user(admin_id, users):
            raise ValueError("Admin user not found.")

        teams = read_data(self.FILE_NAME)

        if any(
            team["name"].casefold() == name.casefold()
            for team in teams
        ):
            raise ValueError("A team with this name already exists.")

        team_id = str(uuid.uuid4())

        new_team = {
            "id": team_id,
            "name": name,
            "description": description,
            "creation_time": datetime.now(timezone.utc).isoformat(),
            "admin": admin_id,
            "users": [admin_id]
        }

        teams.append(new_team)
        write_data(self.FILE_NAME, teams)

        return json.dumps({"id": team_id})

    def list_teams(self) -> str:
        teams = read_data(self.FILE_NAME)

        result = [
            {
                "name": team["name"],
                "description": team["description"],
                "creation_time": team["creation_time"],
                "admin": team["admin"]
            }
            for team in teams
        ]

        return json.dumps(result)

    def describe_team(self, request: str) -> str:
        data = parse_request(request)
        team_id = data.get("id")

        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("A valid team ID is required.")

        teams = read_data(self.FILE_NAME)
        team = self._find_team(team_id, teams)

        if not team:
            raise ValueError("Team not found.")

        result = {
            "name": team["name"],
            "description": team["description"],
            "creation_time": team["creation_time"],
            "admin": team["admin"]
        }

        return json.dumps(result)

    def update_team(self, request: str) -> str:
        data = parse_request(request)
        team_id = data.get("id")
        updated_fields = data.get("team")

        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("A valid team ID is required.")

        if not isinstance(updated_fields, dict):
            raise ValueError("The 'team' field must be a JSON object.")

        allowed_fields = {"name", "description", "admin"}

        if not updated_fields:
            raise ValueError("Provide at least one field to update.")

        if not set(updated_fields).issubset(allowed_fields):
            raise ValueError("The team contains an unsupported field.")

        teams = read_data(self.FILE_NAME)
        team = self._find_team(team_id, teams)

        if not team:
            raise ValueError("Team not found.")

        if "name" in updated_fields:
            name = require_text(updated_fields, "name", 64)

            if any(
                other["id"] != team_id
                and other["name"].casefold() == name.casefold()
                for other in teams
            ):
                raise ValueError("A team with this name already exists.")

            team["name"] = name

        if "description" in updated_fields:
            team["description"] = require_text(
                updated_fields, "description", 128
            )

        if "admin" in updated_fields:
            admin_id = updated_fields["admin"]

            if not isinstance(admin_id, str) or not admin_id.strip():
                raise ValueError("A valid admin ID is required.")

            users = read_data(self.USER_FILE)

            if not self._find_user(admin_id, users):
                raise ValueError("Admin user not found.")

            team["admin"] = admin_id

            # Keep the admin as a team member.
            if admin_id not in team["users"]:
                team["users"].append(admin_id)

        write_data(self.FILE_NAME, teams)

        return json.dumps({"message": "Team updated successfully."})

    def add_users_to_team(self, request: str):
        data = parse_request(request)
        team_id = data.get("id")
        user_ids = data.get("users")

        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("A valid team ID is required.")

        if not isinstance(user_ids, list):
            raise ValueError("'users' must be a list of user IDs.")

        if len(user_ids) > 50:
            raise ValueError("You can add at most 50 users per request.")

        if any(
            not isinstance(user_id, str) or not user_id.strip()
            for user_id in user_ids
        ):
            raise ValueError("Every user ID must be a non-empty string.")

        if len(set(user_ids)) != len(user_ids):
            raise ValueError("Duplicate user IDs are not allowed.")

        teams = read_data(self.FILE_NAME)
        team = self._find_team(team_id, teams)

        if not team:
            raise ValueError("Team not found.")

        users = read_data(self.USER_FILE)

        for user_id in user_ids:
            if not self._find_user(user_id, users):
                raise ValueError(f"User not found: {user_id}")

        for user_id in user_ids:
            if user_id not in team["users"]:
                team["users"].append(user_id)

        write_data(self.FILE_NAME, teams)

        return json.dumps({"message": "Users added successfully."})

    def remove_users_from_team(self, request: str):
        data = parse_request(request)
        team_id = data.get("id")
        user_ids = data.get("users")

        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("A valid team ID is required.")

        if not isinstance(user_ids, list):
            raise ValueError("'users' must be a list of user IDs.")

        if len(user_ids) > 50:
            raise ValueError("You can remove at most 50 users per request.")

        if any(
            not isinstance(user_id, str) or not user_id.strip()
            for user_id in user_ids
        ):
            raise ValueError("Every user ID must be a non-empty string.")

        if len(set(user_ids)) != len(user_ids):
            raise ValueError("Duplicate user IDs are not allowed.")

        teams = read_data(self.FILE_NAME)
        team = self._find_team(team_id, teams)

        if not team:
            raise ValueError("Team not found.")

        if team["admin"] in user_ids:
            raise ValueError("The team admin cannot be removed.")

        team["users"] = [
            member_id for member_id in team["users"]
            if member_id not in user_ids
        ]

        write_data(self.FILE_NAME, teams)

        return json.dumps({"message": "Users removed successfully."})

    def list_team_users(self, request: str):
        data = parse_request(request)
        team_id = data.get("id")

        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("A valid team ID is required.")

        teams = read_data(self.FILE_NAME)
        team = self._find_team(team_id, teams)

        if not team:
            raise ValueError("Team not found.")

        users = read_data(self.USER_FILE)
        result = []

        for user_id in team["users"]:
            user = self._find_user(user_id, users)

            if user:
                result.append({
                    "id": user["id"],
                    "name": user["name"],
                    "display_name": user["display_name"]
                })

        return json.dumps(result)
