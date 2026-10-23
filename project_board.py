
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from project_board_base import ProjectBoardBase
from storage import read_data, write_data, parse_request, require_text


class ProjectBoard(ProjectBoardBase):
    """Implementation of project boards and their tasks."""

    FILE_NAME = "boards.json"

    def _now(self):
        return datetime.now(timezone.utc).isoformat()

    def _find_board(self, board_id, boards):
        return next(
            (board for board in boards if board["id"] == board_id),
            None
        )

    def _find_task(self, task_id, boards):
        for board in boards:
            for task in board.get("tasks", []):
                if task["id"] == task_id:
                    return board, task
        return None, None

    def create_board(self, request: str):
        data = parse_request(request)

        name = require_text(data, "name", 64)
        description = require_text(data, "description", 128)
        team_id = data.get("team_id")

        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("A valid team_id is required.")

        teams = read_data("teams.json")

        if not any(team["id"] == team_id for team in teams):
            raise ValueError("Team not found.")

        boards = read_data(self.FILE_NAME)

        if any(
            board["team_id"] == team_id
            and board["name"].casefold() == name.casefold()
            for board in boards
        ):
            raise ValueError("A board with this name already exists for the team.")

        board_id = str(uuid.uuid4())

        new_board = {
            "id": board_id,
            "name": name,
            "description": description,
            "team_id": team_id,
            "creation_time": self._now(),
            "status": "OPEN",
            "end_time": None,
            "tasks": []
        }

        boards.append(new_board)
        write_data(self.FILE_NAME, boards)

        return json.dumps({"id": board_id})

    def close_board(self, request: str) -> str:
        data = parse_request(request)
        board_id = data.get("id")

        if not isinstance(board_id, str) or not board_id.strip():
            raise ValueError("A valid board ID is required.")

        boards = read_data(self.FILE_NAME)
        board = self._find_board(board_id, boards)

        if not board:
            raise ValueError("Board not found.")

        if board["status"] == "CLOSED":
            raise ValueError("Board is already closed.")

        if any(task["status"] != "COMPLETE" for task in board["tasks"]):
            raise ValueError("All tasks must be COMPLETE before closing the board.")

        board["status"] = "CLOSED"
        board["end_time"] = self._now()

        write_data(self.FILE_NAME, boards)

        return json.dumps({"message": "Board closed successfully."})

    def add_task(self, request: str) -> str:
        data = parse_request(request)

        board_id = data.get("board_id")
        user_id = data.get("user_id")

        if not isinstance(board_id, str) or not board_id.strip():
            raise ValueError("A valid board_id is required.")

        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("A valid user_id is required.")

        title = require_text(data, "title", 64)
        description = require_text(data, "description", 128)

        boards = read_data(self.FILE_NAME)
        board = self._find_board(board_id, boards)

        if not board:
            raise ValueError("Board not found.")

        if board["status"] != "OPEN":
            raise ValueError("Tasks can only be added to an OPEN board.")

        teams = read_data("teams.json")
        team = next(
            (team for team in teams if team["id"] == board["team_id"]),
            None
        )

        if not team:
            raise ValueError("The board's team could not be found.")

        # A task must be assigned to a member of the board's team.
        if user_id not in team.get("users", []):
            raise ValueError("The assigned user must belong to the board's team.")

        if any(
            task["title"].casefold() == title.casefold()
            for task in board["tasks"]
        ):
            raise ValueError("A task with this title already exists on the board.")

        task_id = str(uuid.uuid4())

        new_task = {
            "id": task_id,
            "title": title,
            "description": description,
            "user_id": user_id,
            "creation_time": self._now(),
            "status": "OPEN"
        }

        board["tasks"].append(new_task)
        write_data(self.FILE_NAME, boards)

        return json.dumps({"id": task_id})

    def update_task_status(self, request: str):
        data = parse_request(request)

        task_id = data.get("id")
        status = data.get("status")

        if not isinstance(task_id, str) or not task_id.strip():
            raise ValueError("A valid task ID is required.")

        allowed_statuses = {"OPEN", "IN_PROGRESS", "COMPLETE"}

        if not isinstance(status, str) or status not in allowed_statuses:
            raise ValueError(
                "Status must be OPEN, IN_PROGRESS, or COMPLETE."
            )

        boards = read_data(self.FILE_NAME)
        board, task = self._find_task(task_id, boards)

        if not task:
            raise ValueError("Task not found.")

        if board["status"] != "OPEN":
            raise ValueError("Tasks on a closed board cannot be updated.")

        task["status"] = status
        write_data(self.FILE_NAME, boards)

        return json.dumps({"message": "Task status updated successfully."})

    def list_boards(self, request: str) -> str:
        data = parse_request(request)
        team_id = data.get("id")

        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("A valid team ID is required.")

        teams = read_data("teams.json")

        if not any(team["id"] == team_id for team in teams):
            raise ValueError("Team not found.")

        boards = read_data(self.FILE_NAME)

        result = [
            {"id": board["id"], "name": board["name"]}
            for board in boards
            if board["team_id"] == team_id
            and board["status"] == "OPEN"
        ]

        return json.dumps(result)

    def export_board(self, request: str) -> str:
        data = parse_request(request)
        board_id = data.get("id")

        if not isinstance(board_id, str) or not board_id.strip():
            raise ValueError("A valid board ID is required.")

        boards = read_data(self.FILE_NAME)
        board = self._find_board(board_id, boards)

        if not board:
            raise ValueError("Board not found.")

        users = read_data("users.json")
        user_lookup = {user["id"]: user for user in users}

        output_dir = Path(__file__).resolve().parent / "out"
        output_dir.mkdir(exist_ok=True)

        # Use the board ID in the filename to avoid filename collisions.
        filename = f"board_{board_id}.txt"
        output_path = output_dir / filename

        lines = [
            "=" * 60,
            f"PROJECT BOARD: {board['name']}",
            "=" * 60,
            f"Description : {board['description']}",
            f"Board ID    : {board['id']}",
            f"Team ID     : {board['team_id']}",
            f"Status      : {board['status']}",
            f"Created     : {board['creation_time']}",
            f"Closed      : {board['end_time'] or 'Not closed'}",
            "",
            f"TASKS ({len(board['tasks'])})",
            "-" * 60
        ]

        if not board["tasks"]:
            lines.append("No tasks have been added to this board.")
        else:
            for number, task in enumerate(board["tasks"], start=1):
                assigned_user = user_lookup.get(task["user_id"], {})
                assigned_name = assigned_user.get(
                    "display_name", task["user_id"]
                )

                lines.extend([
                    f"{number}. {task['title']}",
                    f"   Task ID     : {task['id']}",
                    f"   Description : {task['description']}",
                    f"   Assigned to : {assigned_name}",
                    f"   Status      : {task['status']}",
                    f"   Created     : {task['creation_time']}",
                    ""
                ])

        lines.append("=" * 60)

        with output_path.open("w", encoding="utf-8") as file:
            file.write("\n".join(lines))

        return json.dumps({"out_file": filename})
