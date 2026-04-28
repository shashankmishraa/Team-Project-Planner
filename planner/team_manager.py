"""
Team Manager - Concrete implementation of TeamBase for managing teams.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from team_base import TeamBase
from planner.storage import FileStorage
from planner.serializers import (
    parse_json, format_response, validate_required_fields,
    validate_string_length, validate_unique, ValidationError, NotFoundError
)


class TeamManager(TeamBase):
    """Concrete implementation of TeamBase"""
    
    def __init__(self):
        self.storage = FileStorage()
    
    def create_team(self, request: str) -> str:
        """
        Create a new team with validation.
        """
        data = parse_json(request)
        validate_required_fields(data, ['name', 'description', 'admin'])
        
        name = data['name']
        description = data['description']
        admin_id = data['admin']
        
        # Validate constraints
        validate_string_length(name, 'name', 64)
        validate_string_length(description, 'description', 128)
        
        # Check team name uniqueness
        teams = self.storage.get_all_records('teams')
        validate_unique(teams, 'name', name)
        
        # Verify admin user exists
        admin = self.storage.get_by_id('users', admin_id)
        if not admin:
            raise NotFoundError(f"Admin user with id {admin_id} not found")
        
        # Create team
        team_id = self.storage.generate_id()
        team_record = {
            'name': name,
            'description': description,
            'admin': admin_id,
            'members': [admin_id]  # Admin is automatically a member
        }
        
        self.storage.create('teams', team_id, team_record)
        return format_response({'id': team_id})
    
    def list_teams(self) -> str:
        """
        List all teams.
        """
        teams = self.storage.get_all_records('teams')
        result = [
            {
                'name': team['name'],
                'description': team['description'],
                'creation_time': team['creation_time'],
                'admin': team['admin']
            }
            for team in teams
        ]
        return format_response(result)
    
    def describe_team(self, request: str) -> str:
        """
        Describe a specific team by ID.
        """
        data = parse_json(request)
        validate_required_fields(data, ['id'])
        
        team_id = data['id']
        team = self.storage.get_by_id('teams', team_id)
        
        if not team:
            raise NotFoundError(f"Team with id {team_id} not found")
        
        return format_response({
            'name': team['name'],
            'description': team['description'],
            'creation_time': team['creation_time'],
            'admin': team['admin']
        })
    
    def update_team(self, request: str) -> str:
        """
        Update a team's details.
        """
        data = parse_json(request)
        validate_required_fields(data, ['id', 'team'])
        
        team_id = data['id']
        team_updates = data['team']
        
        # Get existing team
        existing_team = self.storage.get_by_id('teams', team_id)
        if not existing_team:
            raise NotFoundError(f"Team with id {team_id} not found")
        
        # Validate name uniqueness if name is being updated
        if 'name' in team_updates:
            validate_string_length(team_updates['name'], 'name', 64)
            teams = self.storage.get_all_records('teams')
            validate_unique(teams, 'name', team_updates['name'], exclude_id=team_id)
        
        # Validate description length
        if 'description' in team_updates:
            validate_string_length(team_updates['description'], 'description', 128)
        
        # Verify admin user exists if admin is being updated
        if 'admin' in team_updates:
            admin = self.storage.get_by_id('users', team_updates['admin'])
            if not admin:
                raise NotFoundError(f"Admin user with id {team_updates['admin']} not found")
        
        # Update the team
        self.storage.update('teams', team_id, team_updates)
        return format_response({'id': team_id})
    
    def add_users_to_team(self, request: str):
        """
        Add users to a team with max 50 users constraint.
        """
        data = parse_json(request)
        validate_required_fields(data, ['id', 'users'])
        
        team_id = data['id']
        user_ids = data['users']
        
        # Get existing team
        team = self.storage.get_by_id('teams', team_id)
        if not team:
            raise NotFoundError(f"Team with id {team_id} not found")
        
        # Check max users constraint (50)
        current_members = set(team.get('members', []))
        new_members = set(user_ids)
        
        if len(current_members.union(new_members)) > 50:
            raise ValidationError("Cannot add users: team has reached maximum capacity of 50 users")
        
        # Verify all users exist
        for user_id in user_ids:
            user = self.storage.get_by_id('users', user_id)
            if not user:
                raise NotFoundError(f"User with id {user_id} not found")
        
        # Add users to members list
        updated_members = list(current_members.union(new_members))
        self.storage.update('teams', team_id, {'members': updated_members})
        return format_response({'id': team_id})
    
    def remove_users_from_team(self, request: str):
        """
        Remove users from a team.
        """
        data = parse_json(request)
        validate_required_fields(data, ['id', 'users'])
        
        team_id = data['id']
        user_ids = data['users']
        
        # Get existing team
        team = self.storage.get_by_id('teams', team_id)
        if not team:
            raise NotFoundError(f"Team with id {team_id} not found")
        
        # Cannot remove admin
        if team['admin'] in user_ids:
            raise ValidationError("Cannot remove the team admin from the team")
        
        # Remove users from members list
        current_members = set(team.get('members', []))
        updated_members = list(current_members - set(user_ids))
        self.storage.update('teams', team_id, {'members': updated_members})
        return format_response({'id': team_id})
    
    def list_team_users(self, request: str):
        """
        List all users in a team.
        """
        data = parse_json(request)
        validate_required_fields(data, ['id'])
        
        team_id = data['id']
        
        # Get team
        team = self.storage.get_by_id('teams', team_id)
        if not team:
            raise NotFoundError(f"Team with id {team_id} not found")
        
        # Get all members
        member_ids = team.get('members', [])
        users = []
        
        for user_id in member_ids:
            user = self.storage.get_by_id('users', user_id)
            if user:  # Only include if user still exists
                users.append({
                    'id': user['id'],
                    'name': user['name'],
                    'display_name': user['display_name']
                })
        
        return format_response(users)
