"""
Board Manager - Concrete implementation of ProjectBoardBase for managing project boards and tasks.
"""
import os

from datetime import datetime
from project_board_base import ProjectBoardBase
from planner.storage import FileStorage
from planner.serializers import (
    parse_json, format_response, validate_required_fields,
    validate_string_length, ValidationError, NotFoundError, BusinessRuleError
)


class BoardManager(ProjectBoardBase):
    """Concrete implementation of ProjectBoardBase"""
    
    def __init__(self):
        self.storage = FileStorage()

    def describe_board(self, request: str) -> str:
        """Describe a specific board by ID."""
        data = parse_json(request)
        validate_required_fields(data, ['id'])

        board_id = data['id']
        board = self.storage.get_by_id('boards', board_id)
        if not board:
            raise NotFoundError(f"Board with id {board_id} not found")

        return format_response(board)
    
    def create_board(self, request: str):
        """
        Create a new board with validation.
        """
        data = parse_json(request)
        validate_required_fields(data, ['name', 'description', 'team_id'])
        
        name = data['name']
        description = data['description']
        team_id = data['team_id']
        
        # Validate constraints
        validate_string_length(name, 'name', 64)
        validate_string_length(description, 'description', 128)
        
        # Verify team exists
        team = self.storage.get_by_id('teams', team_id)
        if not team:
            raise NotFoundError(f"Team with id {team_id} not found")
        
        # Check board name uniqueness for this team
        boards = self.storage.get_all_records('boards')
        for board in boards:
            if board['name'] == name and board['team_id'] == team_id:
                raise ValidationError("board name must be unique for a team")
        
        # Create board
        board_id = self.storage.generate_id()
        board_record = {
            'name': name,
            'description': description,
            'team_id': team_id,
            'status': 'OPEN'
        }
        
        self.storage.create('boards', board_id, board_record)
        return format_response({'id': board_id})
    
    def close_board(self, request: str) -> str:
        """
        Close a board (only if all tasks are COMPLETE).
        """
        data = parse_json(request)
        validate_required_fields(data, ['id'])
        
        board_id = data['id']
        
        # Get board
        board = self.storage.get_by_id('boards', board_id)
        if not board:
            raise NotFoundError(f"Board with id {board_id} not found")
        
        # Check if board is already closed
        if board.get('status') == 'CLOSED':
            raise ValidationError("Board is already closed")
        
        # Check if all tasks are COMPLETE
        tasks = self.storage.get_all_records('tasks')
        board_tasks = [task for task in tasks if task.get('board_id') == board_id]
        
        for task in board_tasks:
            if task.get('status') != 'COMPLETE':
                raise ValidationError(
                    f"Cannot close board: task '{task['title']}' is not marked as COMPLETE"
                )
        
        # Close the board
        updates = {
            'status': 'CLOSED',
            'end_time': datetime.now().isoformat()
        }
        self.storage.update('boards', board_id, updates)
        return format_response({'id': board_id})
    
    def add_task(self, request: str) -> str:
        """
        Add a task to a board (only OPEN boards).
        """
        data = parse_json(request)
        validate_required_fields(data, ['title', 'description', 'user_id', 'board_id'])
        
        title = data['title']
        description = data['description']
        user_id = data['user_id']
        board_id = data['board_id']
        
        # Validate constraints
        validate_string_length(title, 'title', 64)
        validate_string_length(description, 'description', 128)
        
        # Verify board exists
        board = self.storage.get_by_id('boards', board_id)
        if not board:
            raise NotFoundError(f"Board with id {board_id} not found")
        
        # Can only add task to OPEN board
        if board.get('status') != 'OPEN':
            raise BusinessRuleError("Can only add task to an OPEN board")
        
        # Verify user exists
        user = self.storage.get_by_id('users', user_id)
        if not user:
            raise NotFoundError(f"User with id {user_id} not found")

        # Ensure assignee belongs to the board's team
        team = self.storage.get_by_id('teams', board.get('team_id'))
        if not team:
            raise NotFoundError(f"Team with id {board.get('team_id')} not found")
        if user_id not in team.get('members', []):
            raise BusinessRuleError("Task assignee must be a member of the board's team")
        
        # Check task title uniqueness for this board
        tasks = self.storage.get_all_records('tasks')
        for task in tasks:
            if task['title'] == title and task.get('board_id') == board_id:
                raise ValidationError("task title must be unique for a board")
        
        # Create task
        task_id = self.storage.generate_id()
        task_record = {
            'title': title,
            'description': description,
            'user_id': user_id,
            'board_id': board_id,
            'status': 'OPEN'
        }
        
        self.storage.create('tasks', task_id, task_record)
        return format_response({'id': task_id})
    
    def update_task_status(self, request: str):
        """
        Update the status of a task.
        """
        data = parse_json(request)
        validate_required_fields(data, ['id', 'status'])
        
        task_id = data['id']
        new_status = data['status']
        
        # Validate status
        valid_statuses = ['OPEN', 'IN_PROGRESS', 'COMPLETE']
        if new_status not in valid_statuses:
            raise ValidationError(f"Status must be one of: {', '.join(valid_statuses)}")
        
        # Get task
        task = self.storage.get_by_id('tasks', task_id)
        if not task:
            raise NotFoundError(f"Task with id {task_id} not found")
        
        # Update task status
        self.storage.update('tasks', task_id, {'status': new_status})
        return format_response({'id': task_id})
    
    def list_boards(self, request: str) -> str:
        """
        List all OPEN boards for a team.
        """
        data = parse_json(request)
        validate_required_fields(data, ['id'])
        
        team_id = data['id']
        
        # Verify team exists
        team = self.storage.get_by_id('teams', team_id)
        if not team:
            raise NotFoundError(f"Team with id {team_id} not found")
        
        # Get boards for this team
        boards = self.storage.get_all_records('boards')
        team_boards = [
            {
                'id': board['id'],
                'name': board['name']
            }
            for board in boards
            if board.get('team_id') == team_id and board.get('status') == 'OPEN'
        ]
        
        return format_response(team_boards)
    
    def export_board(self, request: str) -> str:
        """
        Export a board to a presentable text file in the out folder.
        """
        data = parse_json(request)
        validate_required_fields(data, ['id'])
        
        board_id = data['id']
        
        # Get board
        board = self.storage.get_by_id('boards', board_id)
        if not board:
            raise NotFoundError(f"Board with id {board_id} not found")
        
        # Get all tasks for this board
        tasks = self.storage.get_all_records('tasks')
        board_tasks = [task for task in tasks if task.get('board_id') == board_id]
        
        # Create output directory if it doesn't exist
        out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'out')
        os.makedirs(out_dir, exist_ok=True)
        
        # Generate filename
        filename = f"board_{board_id}.txt"
        filepath = os.path.join(out_dir, filename)
        
        # Create presentable export
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write(f"PROJECT BOARD: {board['name']}\n")
            f.write("=" * 80 + "\n\n")
            
            f.write(f"Description: {board['description']}\n")
            f.write(f"Status: {board.get('status', 'OPEN')}\n")
            f.write(f"Created: {board['creation_time']}\n")
            if board.get('end_time'):
                f.write(f"Closed: {board['end_time']}\n")
            f.write("\n")
            
            f.write("-" * 80 + "\n")
            f.write(f"TASKS ({len(board_tasks)} total)\n")
            f.write("-" * 80 + "\n\n")
            
            if not board_tasks:
                f.write("No tasks found.\n\n")
            else:
                # Group tasks by status
                tasks_by_status = {}
                for task in board_tasks:
                    status = task.get('status', 'OPEN')
                    if status not in tasks_by_status:
                        tasks_by_status[status] = []
                    tasks_by_status[status].append(task)
                
                # Display tasks by status
                for status in ['OPEN', 'IN_PROGRESS', 'COMPLETE']:
                    status_tasks = tasks_by_status.get(status, [])
                    if status_tasks:
                        f.write(f"\n[{status}] ({len(status_tasks)} tasks)\n")
                        f.write("." * 40 + "\n")
                        
                        for idx, task in enumerate(status_tasks, 1):
                            # Get user info if available
                            user = self.storage.get_by_id('users', task.get('user_id'))
                            user_name = user['display_name'] if user else 'Unknown'
                            
                            f.write(f"\n  Task {idx}: {task['title']}\n")
                            f.write(f"  Description: {task['description']}\n")
                            f.write(f"  Assigned to: {user_name}\n")
                            f.write(f"  Created: {task['creation_time']}\n")
                            f.write("  " + "-" * 30 + "\n")
            
            f.write("\n" + "=" * 80 + "\n")
            f.write("End of Board Report\n")
            f.write("=" * 80 + "\n")
        
        return format_response({'out_file': filename})
