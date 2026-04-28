"""
Django views for the Team Project Planner API.
"""
import json
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt

from planner.user_manager import UserManager
from planner.team_manager import TeamManager
from planner.board_manager import BoardManager
from planner.serializers import ValidationError, NotFoundError, BusinessRuleError

# Initialize managers
user_manager = UserManager()
team_manager = TeamManager()
board_manager = BoardManager()


def handle_exception(e):
    """Convert exceptions to appropriate HTTP responses"""
    if isinstance(e, ValidationError):
        return JsonResponse({'error': str(e)}, status=400)
    elif isinstance(e, NotFoundError):
        return JsonResponse({'error': str(e)}, status=404)
    elif isinstance(e, BusinessRuleError):
        return JsonResponse({'error': str(e)}, status=422)
    else:
        return JsonResponse({'error': str(e)}, status=500)


# User API Endpoints
@csrf_exempt
@require_http_methods(["POST"])
def create_user(request):
    """Create a new user"""
    try:
        data = json.loads(request.body)
        response = user_manager.create_user(json.dumps(data))
        return JsonResponse(json.loads(response), status=201)
    except Exception as e:
        return handle_exception(e)


@csrf_exempt
@require_http_methods(["GET"])
def list_users(request):
    """List all users"""
    try:
        response = user_manager.list_users()
        return JsonResponse(json.loads(response), safe=False, status=200)
    except Exception as e:
        return handle_exception(e)


@csrf_exempt
@require_http_methods(["GET"])
def describe_user(request, user_id):
    """Describe a specific user"""
    try:
        response = user_manager.describe_user(json.dumps({'id': user_id}))
        return JsonResponse(json.loads(response), status=200)
    except Exception as e:
        return handle_exception(e)


@csrf_exempt
@require_http_methods(["PUT", "PATCH"])
def update_user(request, user_id):
    """Update a user"""
    try:
        data = json.loads(request.body)
        data['id'] = user_id
        response = user_manager.update_user(json.dumps(data))
        return JsonResponse(json.loads(response), status=200)
    except Exception as e:
        return handle_exception(e)


@csrf_exempt
@require_http_methods(["GET"])
def get_user_teams(request, user_id):
    """Get all teams for a user"""
    try:
        response = user_manager.get_user_teams(json.dumps({'id': user_id}))
        return JsonResponse(json.loads(response), safe=False, status=200)
    except Exception as e:
        return handle_exception(e)


# Team API Endpoints
@csrf_exempt
@require_http_methods(["POST"])
def create_team(request):
    """Create a new team"""
    try:
        data = json.loads(request.body)
        response = team_manager.create_team(json.dumps(data))
        return JsonResponse(json.loads(response), status=201)
    except Exception as e:
        return handle_exception(e)


@csrf_exempt
@require_http_methods(["GET"])
def list_teams(request):
    """List all teams"""
    try:
        response = team_manager.list_teams()
        return JsonResponse(json.loads(response), safe=False, status=200)
    except Exception as e:
        return handle_exception(e)


@csrf_exempt
@require_http_methods(["GET"])
def describe_team(request, team_id):
    """Describe a specific team"""
    try:
        response = team_manager.describe_team(json.dumps({'id': team_id}))
        return JsonResponse(json.loads(response), status=200)
    except Exception as e:
        return handle_exception(e)


@csrf_exempt
@require_http_methods(["PUT", "PATCH"])
def update_team(request, team_id):
    """Update a team"""
    try:
        data = json.loads(request.body)
        data['id'] = team_id
        response = team_manager.update_team(json.dumps(data))
        return JsonResponse(json.loads(response), status=200)
    except Exception as e:
        return handle_exception(e)


@csrf_exempt
@require_http_methods(["POST"])
def add_users_to_team(request, team_id):
    """Add users to a team"""
    try:
        data = json.loads(request.body)
        data['id'] = team_id
        response = team_manager.add_users_to_team(json.dumps(data))
        return JsonResponse(json.loads(response), status=200)
    except Exception as e:
        return handle_exception(e)


@csrf_exempt
@require_http_methods(["DELETE"])
def remove_users_from_team(request, team_id):
    """Remove users from a team"""
    try:
        data = json.loads(request.body)
        data['id'] = team_id
        response = team_manager.remove_users_from_team(json.dumps(data))
        return JsonResponse(json.loads(response), status=200)
    except Exception as e:
        return handle_exception(e)


@csrf_exempt
@require_http_methods(["GET"])
def list_team_users(request, team_id):
    """List all users in a team"""
    try:
        response = team_manager.list_team_users(json.dumps({'id': team_id}))
        return JsonResponse(json.loads(response), safe=False, status=200)
    except Exception as e:
        return handle_exception(e)


# Board API Endpoints
@csrf_exempt
@require_http_methods(["POST"])
def create_board(request):
    """Create a new board"""
    try:
        data = json.loads(request.body)
        response = board_manager.create_board(json.dumps(data))
        return JsonResponse(json.loads(response), status=201)
    except Exception as e:
        return handle_exception(e)


@csrf_exempt
@require_http_methods(["GET"])
def list_boards(request, team_id):
    """List all boards for a team"""
    try:
        response = board_manager.list_boards(json.dumps({'id': team_id}))
        return JsonResponse(json.loads(response), safe=False, status=200)
    except Exception as e:
        return handle_exception(e)


@csrf_exempt
@require_http_methods(["GET"])
def describe_board(request, board_id):
    """Describe a specific board"""
    try:
        # Reuse board data from storage
        from planner.storage import FileStorage
        storage = FileStorage()
        board = storage.get_by_id('boards', board_id)
        if not board:
            raise NotFoundError(f"Board with id {board_id} not found")
        return JsonResponse(board, status=200)
    except Exception as e:
        return handle_exception(e)


@csrf_exempt
@require_http_methods(["POST"])
def close_board(request, board_id):
    """Close a board"""
    try:
        response = board_manager.close_board(json.dumps({'id': board_id}))
        return JsonResponse(json.loads(response), status=200)
    except Exception as e:
        return handle_exception(e)


@csrf_exempt
@require_http_methods(["POST"])
def add_task(request, board_id):
    """Add a task to a board"""
    try:
        data = json.loads(request.body)
        data['board_id'] = board_id
        response = board_manager.add_task(json.dumps(data))
        return JsonResponse(json.loads(response), status=201)
    except Exception as e:
        return handle_exception(e)


@csrf_exempt
@require_http_methods(["PUT", "PATCH"])
def update_task_status(request, task_id):
    """Update task status"""
    try:
        data = json.loads(request.body)
        data['id'] = task_id
        response = board_manager.update_task_status(json.dumps(data))
        return JsonResponse(json.loads(response), status=200)
    except Exception as e:
        return handle_exception(e)


@csrf_exempt
@require_http_methods(["GET"])
def export_board(request, board_id):
    """Export a board"""
    try:
        response = board_manager.export_board(json.dumps({'id': board_id}))
        return JsonResponse(json.loads(response), status=200)
    except Exception as e:
        return handle_exception(e)
