#!/usr/bin/env python3
"""
Authentication and User Management Utilities
---------------------------------------------
Simple file-based authentication for the evaluation GUI
"""

import json
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, List

USERS_FILE = Path("users.json")
ANNOTATIONS_FILE = Path("expert_annotations.json")

# Default admin user (change password on first login!)
DEFAULT_USERS = {
    "admin": {
        "password_hash": hashlib.sha256("admin123".encode()).hexdigest(),
        "role": "admin",
        "name": "Administrator",
        "created_at": datetime.now().isoformat()
    }
}

def load_users() -> Dict:
    """Load users from file"""
    if not USERS_FILE.exists():
        save_users(DEFAULT_USERS)
        return DEFAULT_USERS
    return json.loads(USERS_FILE.read_text(encoding='utf-8'))

def save_users(users: Dict):
    """Save users to file"""
    USERS_FILE.write_text(json.dumps(users, indent=2, ensure_ascii=False), encoding='utf-8')

def hash_password(password: str) -> str:
    """Hash a password"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(username: str, password: str) -> bool:
    """Verify username and password"""
    users = load_users()
    if username not in users:
        return False
    return users[username]["password_hash"] == hash_password(password)

def get_user_info(username: str) -> Optional[Dict]:
    """Get user information"""
    users = load_users()
    return users.get(username)

def create_user(username: str, password: str, role: str, name: str) -> bool:
    """Create a new user"""
    users = load_users()

    if username in users:
        return False

    users[username] = {
        "password_hash": hash_password(password),
        "role": role,
        "name": name,
        "created_at": datetime.now().isoformat()
    }

    save_users(users)
    return True

def update_user(username: str, updates: Dict) -> bool:
    """Update user information"""
    users = load_users()

    if username not in users:
        return False

    if "password" in updates:
        users[username]["password_hash"] = hash_password(updates["password"])
        del updates["password"]

    users[username].update(updates)
    users[username]["updated_at"] = datetime.now().isoformat()

    save_users(users)
    return True

def delete_user(username: str) -> bool:
    """Delete a user"""
    users = load_users()

    if username not in users or username == "admin":
        return False

    del users[username]
    save_users(users)
    return True

def list_users() -> List[Dict]:
    """List all users"""
    users = load_users()
    return [
        {
            "username": username,
            "name": data["name"],
            "role": data["role"],
            "created_at": data.get("created_at", "N/A")
        }
        for username, data in users.items()
    ]

def load_annotations() -> Dict:
    """Load expert annotations"""
    if not ANNOTATIONS_FILE.exists():
        return {}
    return json.loads(ANNOTATIONS_FILE.read_text(encoding='utf-8'))

def save_annotation(report_name: str, username: str, annotation_type: str, data: Dict):
    """Save an expert annotation"""
    annotations = load_annotations()

    if report_name not in annotations:
        annotations[report_name] = []

    annotation = {
        "username": username,
        "timestamp": datetime.now().isoformat(),
        "type": annotation_type,
        "data": data
    }

    annotations[report_name].append(annotation)

    ANNOTATIONS_FILE.write_text(
        json.dumps(annotations, indent=2, ensure_ascii=False),
        encoding='utf-8'
    )

def get_annotations(report_name: str) -> List[Dict]:
    """Get annotations for a report"""
    annotations = load_annotations()
    return annotations.get(report_name, [])
