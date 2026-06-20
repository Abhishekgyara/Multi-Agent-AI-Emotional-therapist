# utils/session_manager.py
"""
Session management for user data persistence.
Handles user profiles, chat history, and session storage.
"""

import json
import os
import hashlib
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import pandas as pd
from pathlib import Path

class SessionManager:
    """
    Manages user sessions with persistent storage.
    Stores chat history, user profiles, and session data.
    """
    
    def __init__(self, data_dir: str = "data/sessions"):
        """Initialize the session manager."""
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.current_user = None
        self._load_session_data()
    
    def _load_session_data(self):
        """Load or create session data file."""
        self.session_file = self.data_dir / "sessions.json"
        if self.session_file.exists():
            with open(self.session_file, 'r') as f:
                self.sessions = json.load(f)
        else:
            self.sessions = {}
            self._save_session_data()
    
    def _save_session_data(self):
        """Save session data to file."""
        with open(self.session_file, 'w') as f:
            json.dump(self.sessions, f, indent=2, default=str)
    
    def create_user(self, username: str) -> bool:
        """Create a new user profile."""
        if username in self.sessions:
            return False
        
        self.sessions[username] = {
            "username": username,
            "created_at": datetime.now().isoformat(),
            "last_login": datetime.now().isoformat(),
            "chat_history": [],
            "emotion_history": [],
            "games_played": [],
            "stats": {
                "total_sessions": 0,
                "total_messages": 0,
                "emotions_detected": {},
                "exercises_completed": 0
            },
            "preferences": {
                "theme": "light",
                "voice_enabled": True,
                "language": "en"
            }
        }
        self._save_session_data()
        self.current_user = username
        return True
    
    def login_user(self, username: str) -> bool:
        """Login an existing user."""
        if username not in self.sessions:
            return False
        
        self.current_user = username
        self.sessions[username]["last_login"] = datetime.now().isoformat()
        self.sessions[username]["stats"]["total_sessions"] += 1
        self._save_session_data()
        return True
    
    def logout_user(self):
        """Logout current user."""
        if self.current_user:
            self._save_session_data()
            self.current_user = None
    
    def add_chat_message(self, role: str, content: str, details: Dict = None):
        """Add a message to chat history."""
        if not self.current_user:
            return
        
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "details": details or {}
        }
        
        self.sessions[self.current_user]["chat_history"].append(message)
        self.sessions[self.current_user]["stats"]["total_messages"] += 1
        
        # Update emotion history if emotion data available
        if details and "emotion_analysis" in details:
            emotion_data = details["emotion_analysis"]
            if emotion_data.get("emotions_detected"):
                emotion = emotion_data["emotions_detected"][0]
                self.sessions[self.current_user]["emotion_history"].append({
                    "timestamp": datetime.now().isoformat(),
                    "emotion": emotion,
                    "intensity": emotion_data.get("intensity", 5)
                })
                
                # Update emotion stats
                stats = self.sessions[self.current_user]["stats"]
                if emotion not in stats["emotions_detected"]:
                    stats["emotions_detected"][emotion] = 0
                stats["emotions_detected"][emotion] += 1
        
        self._save_session_data()
    
    def get_chat_history(self) -> List[Dict]:
        """Get chat history for current user."""
        if not self.current_user:
            return []
        return self.sessions[self.current_user]["chat_history"]
    
    def get_emotion_history(self) -> pd.DataFrame:
        """Get emotion history as DataFrame for visualization."""
        if not self.current_user:
            return pd.DataFrame()
        
        emotion_history = self.sessions[self.current_user]["emotion_history"]
        if not emotion_history:
            return pd.DataFrame()
        
        df = pd.DataFrame(emotion_history)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df
    
    def get_user_stats(self) -> Dict:
        """Get user statistics."""
        if not self.current_user:
            return {}
        return self.sessions[self.current_user]["stats"]
    
    def clear_history(self):
        """Clear chat history for current user."""
        if self.current_user:
            self.sessions[self.current_user]["chat_history"] = []
            self.sessions[self.current_user]["emotion_history"] = []
            self._save_session_data()
    
    def get_user_preferences(self) -> Dict:
        """Get user preferences."""
        if not self.current_user:
            return {}
        return self.sessions[self.current_user]["preferences"]
    
    def update_preferences(self, preferences: Dict):
        """Update user preferences."""
        if self.current_user:
            self.sessions[self.current_user]["preferences"].update(preferences)
            self._save_session_data()
    
    def export_to_json(self) -> str:
        """Export user data to JSON string."""
        if not self.current_user:
            return ""
        return json.dumps(self.sessions[self.current_user], indent=2)