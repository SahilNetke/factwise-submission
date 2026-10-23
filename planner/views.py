
import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from planner.users import UserManager
from planner.teams import TeamManager
from planner.boards import BoardManager

users = UserManager()
teams = TeamManager()
boards = BoardManager()


def response_for(result):
    try:
        return json.loads(result)
    except (TypeError, json.JSONDecodeError):
        return result


def api_call(operation):
    def view(request):
        if request.method != "POST":
            return JsonResponse(
                {"error": "Use POST for this endpoint"},
                status=405
            )

        try:
            body = request.body.decode("utf-8")
            result = operation(body)
            return JsonResponse(response_for(result), safe=False)
        except (ValueError, KeyError) as exc:
            return JsonResponse({"error": str(exc)}, status=400)
        except Exception:
            return JsonResponse(
                {"error": "Internal server error"},
                status=500
            )

    view.__name__ = getattr(operation, "__name__", "api_view")
    return csrf_exempt(view)


# User APIs
create_user = api_call(users.create_user)
describe_user = api_call(users.describe_user)
update_user = api_call(users.update_user)
get_user_teams = api_call(users.get_user_teams)


def list_users(request):
    if request.method != "GET":
        return JsonResponse({"error": "Use GET"}, status=405)
    return JsonResponse(json.loads(users.list_users()), safe=False)


# Team APIs
create_team = api_call(teams.create_team)
describe_team = api_call(teams.describe_team)
update_team = api_call(teams.update_team)
add_users_to_team = api_call(teams.add_users_to_team)
remove_users_from_team = api_call(teams.remove_users_from_team)
list_team_users = api_call(teams.list_team_users)


def list_teams(request):
    if request.method != "GET":
        return JsonResponse({"error": "Use GET"}, status=405)
    return JsonResponse(json.loads(teams.list_teams()), safe=False)


# Board APIs
create_board = api_call(boards.create_board)
close_board = api_call(boards.close_board)
add_task = api_call(boards.add_task)
update_task_status = api_call(boards.update_task_status)
list_boards = api_call(boards.list_boards)
export_board = api_call(boards.export_board)
