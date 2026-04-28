"""
File-based storage layer for persisting data as JSON files.
Provides thread-safe operations for CRUD operations.
"""
import json
import os
import uuid
import threading
from datetime import datetime
from pathlib import Path


class FileStorage:
    """Thread-safe JSON file storage manager"""
    
    _lock = threading.Lock()
    
    def __init__(self, db_dir='db'):
        self.db_dir = Path(db_dir)
        self.db_dir.mkdir(exist_ok=True)
    
    def _get_file_path(self, entity_type):
        """Get file path for an entity type"""
        return self.db_dir / f"{entity_type}.json"
    
    def load_all(self, entity_type):
        """Load all records of an entity type"""
        file_path = self._get_file_path(entity_type)
        if not file_path.exists():
            return {}
        
        with self._lock:
            with open(file_path, 'r') as f:
                return json.load(f)
    
    def save_all(self, entity_type, data):
        """Save all records of an entity type"""
        file_path = self._get_file_path(entity_type)
        with self._lock:
            with open(file_path, 'w') as f:
                json.dump(data, f, indent=2, default=str)
    
    def get_by_id(self, entity_type, entity_id):
        """Get a single record by ID"""
        data = self.load_all(entity_type)
        return data.get(entity_id)
    
    def create(self, entity_type, entity_id, record):
        """Create a new record"""
        data = self.load_all(entity_type)
        if entity_id in data:
            raise ValueError(f"{entity_type} with id {entity_id} already exists")
        
        record['id'] = entity_id
        record['creation_time'] = datetime.now().isoformat()
        data[entity_id] = record
        self.save_all(entity_type, data)
        return entity_id
    
    def update(self, entity_type, entity_id, updates):
        """Update an existing record"""
        data = self.load_all(entity_type)
        if entity_id not in data:
            raise ValueError(f"{entity_type} with id {entity_id} not found")
        
        data[entity_id].update(updates)
        self.save_all(entity_type, data)
    
    def delete(self, entity_type, entity_id):
        """Delete a record"""
        data = self.load_all(entity_type)
        if entity_id not in data:
            raise ValueError(f"{entity_type} with id {entity_id} not found")
        
        del data[entity_id]
        self.save_all(entity_type, data)
    
    def get_all_records(self, entity_type):
        """Get all records as a list"""
        data = self.load_all(entity_type)
        return list(data.values())
    
    @staticmethod
    def generate_id():
        """Generate a unique UUID"""
        return str(uuid.uuid4())
