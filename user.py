
import json
import uuid
from datetime import datetime, timezone

from user_base import UserBase
from storage import read_data, write_data, parse_request, require_text


class User(UserBase):
    """Implementation of the user management APIs."""

    FILE_NAME = "users.json"

    def create_user(self, request: str) -> str:
        data = parse_request(request)

        name = require_text(data, "name", 64)
        display_name = require_text(data, "display_name", 64)

        users = read_data(self.FILE_NAME)

        # User names must be unique.
        if any(
            user["name"].casefold() == name.casefold()
            for user in users
        ):
            raise ValueError("A user with this name already exists.")

        user_id = str(uuid.uuid4())

        new_user = {
            "id": user_id,
            "name": name,
            "display_name": display_name,
            "creation_time": datetime.now(timezone.utc).isoformat(),
        }

        users.append(new_user)
        write_data(self.FILE_NAME, users)

        return json.dumps({"id": user_id})

    def list_users(self) -> str:
        users = read_data(self.FILE_NAME)

        result = [
            {
                "name": user["name"],
                "display_name": user["display_name"],
                "creation_time": user["creation_time"],
            }
            for user in users
        ]

        return json.dumps(result)

    def describe_user(self, request: str) -> str:
        data = parse_request(request)
        user_id = data.get("id")

        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("A valid user id is required.")

        users = read_data(self.FILE_NAME)

        for user in users:
            if user["id"] == user_id:
                result = {
                    "name": user["name"],
                    "display_name": user["display_name"],
                    "creation_time": user["creation_time"],
                }
                return json.dumps(result)

        raise ValueError("User not found.")

    def update_user(self, request: str) -> str:
        data = parse_request(request)
        user_id = data.get("id")
        updated_fields = data.get("user")

        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("A valid user id is required.")

        if not isinstance(updated_fields, dict):
            raise ValueError("The 'user' field must be a JSON object.")

        # User names cannot be changed.
        if "name" in updated_fields:
            raise ValueError("User name cannot be updated.")

        display_name = require_text(
            updated_fields, "display_name", 128
        )

        users = read_data(self.FILE_NAME)

        for user in users:
            if user["id"] == user_id:
                user["display_name"] = display_name
                write_data(self.FILE_NAME, users)
                return json.dumps(
                    {"message": "User updated successfully."}
                )

        raise ValueError("User not found.")

    def get_user_teams(self, request: str) -> str:
        data = parse_request(request)
        user_id = data.get("id")

        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("A valid user id is required.")

        users = read_data(self.FILE_NAME)

        if not any(user["id"] == user_id for user in users):
            raise ValueError("User not found.")

        teams = read_data("teams.json")
        result = []

        for team in teams:
            # Team implementation will store member IDs in "users".
            member_ids = team.get("users", [])

            if user_id in member_ids:
                result.append({
                    "name": team["name"],
                    "description": team["description"],
                    "creation_time": team["creation_time"],
                })

        return json.dumps(result)
