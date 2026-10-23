
import json

from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt

from user import User
from team import Team
from project_board import ProjectBoard


def run_service(request, service, method_name, has_body=True, http_method="POST"):
    if request.method != http_method:
        return JsonResponse(
            {"error": f"Use the {http_method} method."},
            status=405,
        )

    try:
        if has_body:
            payload = json.loads(request.body.decode("utf-8"))
            result = getattr(service, method_name)(json.dumps(payload))
        else:
            result = getattr(service, method_name)()

        return HttpResponse(result, content_type="application/json")

    except (ValueError, json.JSONDecodeError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    except Exception:
        return JsonResponse(
            {"error": "An internal server error occurred."},
            status=500,
        )


@csrf_exempt
def users(request, action):
    actions = {
        "create": ("create_user", True, "POST"),
        "list": ("list_users", False, "GET"),
        "describe": ("describe_user", True, "POST"),
        "update": ("update_user", True, "POST"),
        "teams": ("get_user_teams", True, "POST"),
    }

    if action not in actions:
        return JsonResponse({"error": "Unknown user action."}, status=404)

    method, has_body, http_method = actions[action]
    return run_service(request, User(), method, has_body, http_method)


@csrf_exempt
def teams(request, action):
    actions = {
        "create": ("create_team", True, "POST"),
        "list": ("list_teams", False, "GET"),
        "describe": ("describe_team", True, "POST"),
        "update": ("update_team", True, "POST"),
        "add-users": ("add_users_to_team", True, "POST"),
        "remove-users": ("remove_users_from_team", True, "POST"),
        "users": ("list_team_users", True, "POST"),
    }

    if action not in actions:
        return JsonResponse({"error": "Unknown team action."}, status=404)

    method, has_body, http_method = actions[action]
    return run_service(request, Team(), method, has_body, http_method)


@csrf_exempt
def boards(request, action):
    actions = {
        "create": ("create_board", True, "POST"),
        "close": ("close_board", True, "POST"),
        "add-task": ("add_task", True, "POST"),
        "task-status": ("update_task_status", True, "POST"),
        "list": ("list_boards", True, "POST"),
        "export": ("export_board", True, "POST"),
    }

    if action not in actions:
        return JsonResponse({"error": "Unknown board action."}, status=404)

    method, has_body, http_method = actions[action]
    return run_service(
        request, ProjectBoard(), method, has_body, http_method
    )
