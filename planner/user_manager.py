"""
User Manager - Concrete implementation of UserBase for managing users.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from user_base import UserBase
from planner.storage import FileStorage
from planner.serializers import (
    parse_json, format_response, validate_required_fields,
    validate_string_length, validate_unique, ValidationError, NotFoundError
)


class UserManager(UserBase):
    """Concrete implementation of UserBase"""
    
    def __init__(self):
        self.storage = FileStorage()
    
    def create_user(self, request: str) -> str:
        """
        Create a new user with validation.
        """
        data = parse_json(request)
        validate_required_fields(data, ['name', 'display_name'])
        
        name = data['name']
        display_name = data['display_name']
        
        # Validate constraints
        validate_string_length(name, 'name', 64)
        validate_string_length(display_name, 'display_name', 64)
        
        # Check uniqueness
        users = self.storage.get_all_records('users')
        validate_unique(users, 'name', name)
        
        # Create user
        user_id = self.storage.generate_id()
        user_record = {
            'name': name,
            'display_name': display_name
        }
        
        self.storage.create('users', user_id, user_record)
        return format_response({'id': user_id})
    
    def list_users(self) -> str:
        """
        List all users.
        """
        users = self.storage.get_all_records('users')
        result = [
            {
                'name': user['name'],
                'display_name': user['display_name'],
                'creation_time': user['creation_time']
            }
            for user in users
        ]
        return format_response(result)
    
    def describe_user(self, request: str) -> str:
        """
        Describe a specific user by ID.
        """
        data = parse_json(request)
        validate_required_fields(data, ['id'])
        
        user_id = data['id']
        user = self.storage.get_by_id('users', user_id)
        
        if not user:
            raise NotFoundError(f"User with id {user_id} not found")
        
        return format_response({
            'name': user['name'],
            'display_name': user['display_name'],
            'creation_time': user['creation_time']
        })
    
    def update_user(self, request: str) -> str:
        """
        Update a user's display_name (name cannot be updated).
        """
        data = parse_json(request)
        validate_required_fields(data, ['id', 'user'])
        
        user_id = data['id']
        user_updates = data['user']
        
        # Get existing user
        existing_user = self.storage.get_by_id('users', user_id)
        if not existing_user:
            raise NotFoundError(f"User with id {user_id} not found")
        
        # Name cannot be updated
        if 'name' in user_updates and user_updates['name'] != existing_user['name']:
            raise ValidationError("user name cannot be updated")
        
        # Validate display_name length (max 128 for update)
        if 'display_name' in user_updates:
            validate_string_length(user_updates['display_name'], 'display_name', 128)
        
        # Update the user
        updates = {}
        if 'display_name' in user_updates:
            updates['display_name'] = user_updates['display_name']
        
        self.storage.update('users', user_id, updates)
        return format_response({'id': user_id})
    
    def get_user_teams(self, request: str) -> str:
        """
        Get all teams that a user belongs to.
        """
        data = parse_json(request)
        validate_required_fields(data, ['id'])
        
        user_id = data['id']
        
        # Verify user exists
        user = self.storage.get_by_id('users', user_id)
        if not user:
            raise NotFoundError(f"User with id {user_id} not found")
        
        # Find teams where user is a member or admin
        teams = self.storage.get_all_records('teams')
        user_teams = []
        
        for team in teams:
            # Check if user is admin or in members list
            if team.get('admin') == user_id or user_id in team.get('members', []):
                user_teams.append({
                    'name': team['name'],
                    'description': team['description'],
                    'creation_time': team['creation_time']
                })
        
        return format_response(user_teams)
